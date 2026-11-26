#!/usr/bin/env python3
"""Builds the result tables of the report from the recorded data.

Usage: report-tables.py <lifecycle campaign dir> <complexity dir> <out dir>

Reads `summary.json` of the lifecycle campaign (written by life-analyze.py) and the per-tree JSON
files of complexity.py, and writes Markdown fragments and CSV files to the output directory. The
report's prose includes the fragments; no number in the report is typed by hand.
"""
import csv
import json
import os
import sys

MIB = 1 << 20
NAMES = {"base-m0": "Baseline", "a1": "Alternative 1", "a2": "Alternative 2", "a3": "Alternative 3", "a4": "Alternative 4"}
WORKLOADS = {"transfer": "transfer", "contract_call": "contract call", "two_claims": "two signatures"}


def name(label):
    return NAMES["base-m0"] if label == "base-m0" else NAMES[label.split("-")[0]]


def fmt(value, digits=0):
    return "n/a" if value is None else f"{value:,.{digits}f}"


def stat(row, key, unit, digits):
    median = row[f"{key}_median_{unit}"]
    if median is None:
        return "n/a"
    return f"{median:,.{digits}f} ({row[f'{key}_p95_{unit}']:,.{digits}f}; {row[f'{key}_sd_{unit}']:,.{digits}f})"


def table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" if i == 0 else "---:" for i in range(len(headers))) + "|"]
    return "\n".join(out + ["| " + " | ".join(str(c) for c in row) + " |" for row in rows])


def lifecycle(rows, milestone, out, write_csv):
    labels = ["base-m0"] + [f"a{i}-m{milestone}" for i in (1, 2, 3, 4)]
    labels = [l for l in labels if any(r["label"] == l for r in rows)]
    pick = lambda label, workload, n, threads="default": next(
        (r for r in rows if r["label"] == label and r["workload"] == workload and r["n"] == n
         and str(r["rayon_num_threads"]) == threads), None)
    parts = []
    for workload, title in WORKLOADS.items():
        present = [l for l in labels if pick(l, workload, "1")]
        if not present:
            continue
        parts += [f"#### Workload: {title}", ""]
        body = []
        for l in present:
            r = pick(l, workload, "1")
            body.append([name(l), fmt(r["tx_canonical_bytes"]), fmt(r["tx_bytes_beside"]), fmt(r["rpc_bytes"]),
                         fmt(r["peer_bytes"]), fmt(r["signatures_per_tx"]), fmt(r["gas_per_tx"]), fmt(r["tx_gas_reserved"])])
        parts += ["One transaction:", "", table(
            ["", "Canonical transaction, bytes", "Signature bytes beside it", "Submitted, bytes", "Between peers, bytes",
             "Signatures", "Gas used", "Gas reserved by the builder"], body), ""]
        body = []
        for l in present:
            r = pick(l, workload, "max")
            if not r:
                continue
            body.append([name(l), fmt(r["included"]), fmt(r["gas_limited_transactions"]), r["stopped_by"],
                         f"{100 * r['block_gas_used'] / 200_000_000:.1f}%", fmt(r["block_rlp_bytes"]),
                         fmt(r["block_aggregate_proof_bytes"]), f"{r['block_total_bytes'] / MIB:.3f}",
                         fmt(r["block_bytes_per_tx"]), f"{r['pool_bytes_for_included'] / MIB:.3f}"])
        parts += ["The fullest block at a gas limit of 200,000,000:", "", table(
            ["", "Transactions included", "The gas limit alone admits (computed)", "What stopped the builder", "Block gas used",
             "Block, bytes", "of which aggregate proof", "Block, MiB", "Block bytes per transaction",
             "Peer form of those transactions, MiB (computed)"], body), ""]
        body = []
        for l in present:
            for n in ("256", "max"):
                r = pick(l, workload, n)
                if not r:
                    continue
                one = pick(l, workload, n, "1")
                body.append([name(l), fmt(r["included"]), stat(r, "admission_rpc", "us", 1), stat(r, "admission_peer", "us", 1),
                             stat(r, "build", "ms", 2), stat(r, "add_block", "ms", 2), stat(r, "pipeline", "ms", 2),
                             stat(one, "pipeline", "ms", 2) if one else "n/a", r["iterations"]])
        parts += ["Times, as median (95th percentile; standard deviation):", "", table(
            ["", "Transactions", "Admission by RPC, µs per transaction", "Admission from a peer, µs per transaction",
             "Block construction, ms", "Import, sequential path, ms", "Import, pipeline, all threads, ms",
             "Import, pipeline, one execution thread, ms", "Iterations"], body), ""]
    open(os.path.join(out, f"tables-lifecycle-m{milestone}.md"), "w").write("\n".join(parts))
    keep = [r for r in rows if r["label"] in labels]
    if keep and write_csv:
        with open(os.path.join(out, f"lifecycle-m{milestone}.csv"), "w", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(keep[0]))
            writer.writeheader()
            writer.writerows(keep)
    return labels


def scaling(rows, milestone, out):
    labels = ["base-m0"] + [f"a{i}-m{milestone}" for i in (1, 2, 3, 4)]
    sizes = ["1", "16", "64", "128", "256", "max"]
    body = []
    for l in labels:
        for n in sizes:
            r = next((r for r in rows if r["label"] == l and r["workload"] == "transfer" and r["n"] == n
                      and str(r["rayon_num_threads"]) == "default"), None)
            if r:
                body.append([name(l), n, fmt(r["included"]), fmt(r["block_total_bytes"]), fmt(r["block_gas_used"]),
                             fmt(r["build_median_ms"], 2), fmt(r["add_block_median_ms"], 2), fmt(r["pipeline_median_ms"], 2)])
    if body:
        open(os.path.join(out, f"tables-scaling-m{milestone}.md"), "w").write(table(
            ["", "Block size", "Included", "Block, bytes", "Block gas used", "Construction, ms (median)",
             "Import, sequential, ms", "Import, pipeline, ms"], body) + "\n")


def complexity(directory, out):
    order = ["a1-m1", "a2-m1", "a3-m1", "a4-m1", "a1-m2", "a2-m2", "a3-m2", "a4-m2"]
    data = {}
    for label in order:
        path = os.path.join(directory, f"{label}.json")
        if os.path.exists(path):
            data[label] = json.load(open(path))
    components = sorted({row["component"] for d in data.values() for row in d["rows"] if row["category"] == "production"})
    lines = []
    for milestone in (1, 2):
        labels = [l for l in order if l.endswith(f"m{milestone}") and l in data]
        if not labels:
            continue
        body = []
        for component in components:
            cells = []
            for l in labels:
                row = next((r for r in data[l]["rows"] if r["category"] == "production" and r["component"] == component), None)
                cells.append(f"+{row['added']:,} / -{row['deleted']:,}" if row else "")
            if any(cells):
                body.append([component, *cells])
        body.append(["**Production code, total**", *[f"**+{data[l]['totals']['production']['added']:,} / -{data[l]['totals']['production']['deleted']:,}**" for l in labels]])
        for category in ("tests", "documentation", "tooling", "generated or lock", "build configuration"):
            body.append([category.capitalize(), *[
                f"+{data[l]['totals'].get(category, {}).get('added', 0):,} / -{data[l]['totals'].get(category, {}).get('deleted', 0):,}"
                for l in labels]])
        lines += [f"#### Milestone {milestone}: lines added / deleted" + (" over the milestone-1 tree" if milestone == 2 else ""), "",
                  table(["Component", *[name(l) for l in labels]], body), ""]
    open(os.path.join(out, "tables-complexity.md"), "w").write("\n".join(lines))


def main():
    life, comp, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    summary = json.load(open(os.path.join(life, "summary.json")))
    rows = summary["rows"]
    for milestone in (1, 2):
        lifecycle(rows, milestone, out, True)
        scaling(rows, milestone, out)
    complexity(comp, out)
    json.dump(summary, open(os.path.join(out, "lifecycle.json"), "w"), indent=1)
    print(sorted(os.listdir(out)))


if __name__ == "__main__":
    main()
