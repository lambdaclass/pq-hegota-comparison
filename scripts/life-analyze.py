#!/usr/bin/env python3
"""Summarizes a lifecycle campaign (the records `pqx::lifecycle` wrote).

Usage: life-analyze.py <campaign dir> [--workloads transfer,contract_call,two_claims]

Reads every `<id>-m<milestone>.results.jsonl` and `.microbench.jsonl` in the directory and writes
summary.csv (one row per alternative, milestone, workload, block size and thread setting),
summary.json (the same rows) and summary.md (the tables of the report). Statistics are the ones
the harness computed from its samples: median, 95th percentile (nearest rank), sample standard
deviation. Nothing is re-derived here except unit conversions and per-transaction divisions.
"""
import csv
import glob
import json
import os
import sys

MIB = 1 << 20
ORDER = ["base-m0", "a1-m1", "a2-m1", "a3-m1", "a4-m1", "a1-m2", "a2-m2", "a3-m2", "a4-m2"]
NAMES = {
    "base-m0": "Baseline (secp256k1)", "a1-m1": "A1 M1", "a2-m1": "A2 M1", "a3-m1": "A3 M1", "a4-m1": "A4 M1",
    "a1-m2": "A1 M2", "a2-m2": "A2 M2", "a3-m2": "A3 M2", "a4-m2": "A4 M2",
}
N_ORDER = ["1", "16", "64", "128", "256", "512", "1024", "2048", "max"]


def t(timing, key, scale):
    return None if not timing else timing[key] / scale


def stopped_by(record):
    """What stopped the builder at the fullest block. The harness names the block gas limit, the
    block size limit and the pool size; a limit of the proposal's own it reports as undetermined.
    The record's own list of limits then tells which: the enforced block limit whose bound is the
    number of transactions the builder included."""
    reason = record["capacity"]["stopped_by"]
    if reason != "undetermined":
        return reason
    for limit in record.get("limits", []):
        if (limit.get("enforced_by_the_implementation") and limit.get("scope") == "block"
                and limit.get("bound") == record["included"]):
            return limit["name"]
    return reason


def flatten(record):
    label = f"{record['alternative_id']}-m{record['milestone']}"
    sizes, gas, capacity = record["sizes"], record["gas"], record["capacity"]
    timings, threads = record["timings_ns"], record["threads"]
    included = record["included"]
    row = {
        "label": label, "alternative": record["alternative"], "milestone": record["milestone"],
        "proposal": record["proposal"], "fork": record["fork"], "workload": record["workload"],
        "n": record["n"], "included": included, "offered": record["offered"],
        "rayon_num_threads": threads["RAYON_NUM_THREADS"] or "default",
        "pipeline_threads": threads["block_pipeline_execution_threads"],
        "iterations": record["iterations"], "run_id": record["run_id"],
        "tx_canonical_bytes": sizes["transaction_canonical_bytes"],
        "tx_bytes_beside": sizes["witness_bytes_beside_one_transaction"],
        "rpc_bytes": sizes["rpc_submission_bytes_one_transaction"],
        "peer_bytes": sizes["peer_exchange_bytes_one_transaction"],
        "announcement_bytes": sizes["announcement_bytes_one_transaction"],
        "block_rlp_bytes": sizes["block_rlp_bytes"],
        "block_bytes_outside_rlp": sizes["block_bytes_outside_rlp"],
        "block_total_bytes": sizes["block_exchanged_bytes"],
        "block_witness_bytes": sizes["block_witness_bytes"],
        "block_aggregate_proof_bytes": sizes["block_aggregate_proof_bytes"],
        "empty_block_bytes": sizes["empty_block_exchanged_bytes"],
        "block_bytes_per_tx": sizes["block_bytes_per_transaction"],
        "pool_bytes_for_included": sizes["peer_exchange_bytes_one_transaction"] * included,
        "block_gas_used": gas["block_gas_used"],
        "gas_per_tx": gas["block_gas_used_per_transaction"],
        # What the builder reserves for the transaction under the fork of the run, as the adapter
        # computes it; the harness's own `first_transaction_gas_limit` uses the fork-less function,
        # which answers with the previous fork's rules on branches whose gas changes at the fork.
        "tx_gas_reserved": gas["first_transaction_profile"]["max_gas"],
        "mandatory_gas": gas["first_transaction_profile"]["mandatory_gas"],
        "calldata_floor_gas": gas["first_transaction_profile"]["calldata_floor_gas"],
        "signatures_per_tx": gas["first_transaction_profile"]["signatures"],
        "gas_limited_transactions": capacity["gas_limited_transactions"],
        "stopped_by": stopped_by(record),
        "peak_resident_bytes": record["memory"].get("peak_resident_bytes"),
    }
    for name, timing, scale, unit in (
        ("admission_rpc", timings.get("admission_rpc_per_transaction"), 1e3, "us"),
        ("admission_peer", timings.get("admission_peer_per_transaction"), 1e3, "us"),
        ("build", timings.get("block_construction"), 1e6, "ms"),
        ("add_block", (timings.get("block_import") or {}).get("add_block"), 1e6, "ms"),
        ("pipeline", (timings.get("block_import") or {}).get("add_block_pipeline"), 1e6, "ms"),
    ):
        for stat in ("median", "p95", "sd"):
            row[f"{name}_{stat}_{unit}"] = t(timing, stat, scale)
        row[f"{name}_samples"] = timing["count"] if timing else 0
    return row


def table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" if i == 0 else "---:" for i in range(len(headers))) + "|"]
    out += ["| " + " | ".join(str(cell) for cell in row) + " |" for row in rows]
    return "\n".join(out)


def num(value, digits=0):
    if value is None:
        return "n/a"
    return f"{value:,.{digits}f}"


def main():
    directory = sys.argv[1]
    workloads = ["transfer", "contract_call", "two_claims"]
    if "--workloads" in sys.argv:
        workloads = sys.argv[sys.argv.index("--workloads") + 1].split(",")
    rows, unsupported, micro, does_not_fit = [], [], [], []
    for path in sorted(glob.glob(os.path.join(directory, "*.results.jsonl"))):
        for line in open(path):
            record = json.loads(line)
            if not record.get("supported", True):
                unsupported.append((f"{record['alternative_id']}-m{record['milestone']}", record["workload"],
                                    record.get("reason", "")))
                continue
            if record.get("fits") is False:
                does_not_fit.append((f"{record['alternative_id']}-m{record['milestone']}", record["workload"],
                                     record["n"], record["included"]))
                continue
            rows.append(flatten(record))
    for path in sorted(glob.glob(os.path.join(directory, "*.microbench.jsonl"))):
        micro += [json.loads(line) for line in open(path)]
    key = lambda r: (ORDER.index(r["label"]) if r["label"] in ORDER else 99, r["workload"],
                     N_ORDER.index(r["n"]) if r["n"] in N_ORDER else 50, str(r["rayon_num_threads"]))
    rows.sort(key=key)
    with open(os.path.join(directory, "summary.csv"), "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    json.dump({"rows": rows, "unsupported": sorted(set(unsupported)), "does_not_fit": sorted(set(does_not_fit))}, open(os.path.join(directory, "summary.json"), "w"), indent=1)

    labels = [label for label in ORDER if any(r["label"] == label for r in rows)]
    pick = lambda label, workload, n, threads="default": next(
        (r for r in rows if r["label"] == label and r["workload"] == workload and r["n"] == n
         and str(r["rayon_num_threads"]) == threads), None)
    lines = [f"# Lifecycle campaign: {os.path.basename(os.path.normpath(directory))}", ""]
    for workload in workloads:
        lines += [f"## Workload `{workload}`", "", "### One transaction", ""]
        body = []
        for label in labels:
            r = pick(label, workload, "1")
            if r:
                body.append([NAMES.get(label, label), num(r["tx_canonical_bytes"]), num(r["tx_bytes_beside"]),
                             num(r["rpc_bytes"]), num(r["peer_bytes"]), num(r["block_total_bytes"] - r["empty_block_bytes"]),
                             num(r["gas_per_tx"]), num(r["tx_gas_reserved"])])
        lines += [table(["", "Canonical tx, bytes", "Beside the tx, bytes", "Submitted (RPC), bytes",
                         "Between peers, bytes", "Block bytes it adds", "Gas used", "Gas reserved"], body), ""]
        lines += ["### Most that fits in the block", ""]
        body = []
        for label in labels:
            r = pick(label, workload, "max")
            if r:
                body.append([NAMES.get(label, label), num(r["included"]), num(r["gas_limited_transactions"]),
                             r["stopped_by"], num(r["gas_per_tx"]), num(r["block_rlp_bytes"]),
                             num(r["block_bytes_outside_rlp"]), f"{r['block_total_bytes'] / MIB:.3f}",
                             num(r["block_bytes_per_tx"]), f"{r['pool_bytes_for_included'] / MIB:.3f}"])
        lines += [table(["", "Transactions included", "Gas alone would admit", "Stopped by", "Gas per tx",
                         "Block RLP, bytes", "Beside the RLP, bytes", "Block, MiB", "Block bytes per tx",
                         "Pool bytes for them, MiB"], body), ""]
        lines += ["### Times (median; p95; sd)", ""]
        body = []
        cell = lambda r, name, unit, digits: "n/a" if r[f"{name}_median_{unit}"] is None else (
            f"{r[f'{name}_median_{unit}']:,.{digits}f}; {r[f'{name}_p95_{unit}']:,.{digits}f}; {r[f'{name}_sd_{unit}']:,.{digits}f}")
        for label in labels:
            for n in N_ORDER:
                r = pick(label, workload, n)
                if not r:
                    continue
                one = pick(label, workload, n, "1")
                body.append([NAMES.get(label, label), n, num(r["included"]), cell(r, "admission_rpc", "us", 1),
                             cell(r, "admission_peer", "us", 1), cell(r, "build", "ms", 2), cell(r, "add_block", "ms", 2),
                             cell(r, "pipeline", "ms", 2), cell(one, "pipeline", "ms", 2) if one else "",
                             r["iterations"]])
        lines += [table(["", "N", "Included", "Admission RPC, us per tx", "Admission from a peer, us per tx",
                         "Block construction, ms", "Import `add_block`, ms",
                         f"Import pipeline, ms (all threads)", "Import pipeline, ms (1 thread)", "Iterations"], body), ""]
    if micro:
        lines += ["## Verification micro-benchmark", ""]
        body = []
        for m in sorted(micro, key=lambda m: ORDER.index(f"{m['alternative_id']}-m{m['milestone']}")
                        if f"{m['alternative_id']}-m{m['milestone']}" in ORDER else 99):
            single = m["single_verification_ns"]
            batches = "; ".join(
                f"{b['signatures_per_batch']} on {b['threads']} thread(s): {b['batch_ns']['median'] / 1e6:.2f} ms"
                for b in m.get("batches", []))
            body.append([NAMES.get(f"{m['alternative_id']}-m{m['milestone']}", m["alternative"]), m["signature_scheme"],
                         m["signature_bytes"], f"{single['median'] / 1e3:.1f}", f"{single['p95'] / 1e3:.1f}",
                         f"{single['sd'] / 1e3:.1f}", single["count"], batches])
        lines += [table(["", "Scheme", "Signature, bytes", "One verification, us (median)", "p95", "sd", "Samples",
                         "Batches"], body), ""]
    if does_not_fit:
        lines += ["## Block sizes that do not fit", "",
                  "A fixed size the block cannot hold is not measured; the fullest block is the `max` row.", ""]
        lines += [f"- {NAMES.get(l, l)}, `{w}`, {n} transactions: the builder includes {i}"
                  for l, w, n, i in sorted(set(does_not_fit), key=lambda x: (ORDER.index(x[0]) if x[0] in ORDER else 99, x[1], int(x[2])))] + [""]
    if unsupported:
        lines += ["## Not supported", ""] + [f"- {NAMES.get(l, l)}, `{w}`: {reason}" for l, w, reason in sorted(set(unsupported))] + [""]
    open(os.path.join(directory, "summary.md"), "w").write("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
