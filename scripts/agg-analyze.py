#!/usr/bin/env python3
"""Summarizes a recorded aggregation campaign (the JSON lines `aggbench` wrote).

Usage: agg-analyze.py <campaign dir>

Reads batch.jsonl, leaf.jsonl, rate.jsonl, threads.jsonl and mixed.jsonl, groups the lines by
configuration and writes summary.csv, summary.json and summary.md next to them. Every statistic is
over the measured iterations of one configuration (warm-up iterations were never written):
median, 95th percentile (nearest rank), sample standard deviation and its ratio to the mean.
Verification times pool every verification of every iteration. "Native" is verifying each of the
batch's signatures one by one on one thread, the work a validator does without aggregation.
"""
import csv
import json
import math
import pathlib
import statistics
import sys

SIGNATURE_BYTES = 7740


def stats(values):
    values = sorted(values)
    count = len(values)
    mean = statistics.fmean(values)
    sd = statistics.stdev(values) if count > 1 else 0.0
    return {
        "n": count,
        "median": statistics.median(values),
        "p95": values[max(0, math.ceil(0.95 * count) - 1)],
        "min": values[0],
        "max": values[-1],
        "sd": sd,
        "cv": sd / mean if mean else 0.0,
    }


def load(directory):
    groups = {}
    for name in ("batch", "leaf", "rate", "threads", "mixed"):
        path = directory / f"{name}.jsonl"
        if not path.exists():
            continue
        for line in path.read_text().splitlines():
            record = json.loads(line)
            key = (name, record["n"], record["leaf"], record["fan_in"], record["leaf_rate"], record["node_rate"],
                   record["threads"], record["prover"])
            groups.setdefault(key, []).append(record)
    return groups


def summarize(key, records):
    sweep, n, leaf, fan_in, leaf_rate, node_rate, threads, prover = key
    prove = stats([r["total_seconds"] for r in records])
    verify = stats([v for r in records for v in r["verify_seconds"]])
    native = stats([v for r in records for v in r["native_verify_all_seconds"]])
    proof_bytes = sorted({r["proof_bytes"] for r in records})
    leaves = [x for r in records for x in r["leaf_seconds"]]
    nodes = [x for r in records for level in r["node_seconds"] for x in level]
    row = {
        "sweep": sweep, "signatures": n, "leaf": leaf, "fan_in": fan_in, "leaf_rate": leaf_rate,
        "node_rate": node_rate, "threads": threads, "prover": prover, "iterations": prove["n"],
        "leaves": len(records[0]["leaf_seconds"]),
        "levels": len(records[0]["node_seconds"]),
        "prove_median_s": prove["median"], "prove_p95_s": prove["p95"], "prove_sd_s": prove["sd"],
        "prove_cv": prove["cv"], "prove_min_s": prove["min"], "prove_max_s": prove["max"],
        "signatures_per_s": n / prove["median"],
        "leaf_median_s": statistics.median(leaves),
        "node_median_s": statistics.median(nodes) if nodes else 0.0,
        "proof_bytes_min": proof_bytes[0], "proof_bytes_max": proof_bytes[-1],
        "raw_signature_bytes": n * SIGNATURE_BYTES,
        "proof_over_raw": proof_bytes[-1] / (n * SIGNATURE_BYTES),
        "verify_median_ms": verify["median"] * 1e3, "verify_p95_ms": verify["p95"] * 1e3,
        "verify_sd_ms": verify["sd"] * 1e3,
        "native_verify_median_ms": native["median"] * 1e3, "native_verify_p95_ms": native["p95"] * 1e3,
        "native_per_signature_us": native["median"] / n * 1e6,
        "verify_over_native": verify["median"] / native["median"],
        "peak_rss_gib": max(r["peak_rss_bytes"] for r in records) / 2**30,
        "setup_s": statistics.median(r["setup_seconds"] for r in records),
    }
    return row


def table(rows, columns):
    head = "| " + " | ".join(title for title, _ in columns) + " |"
    rule = "|" + "|".join("---:" for _ in columns) + "|"
    body = ["| " + " | ".join(render(row) for _, render in columns) + " |" for row in rows]
    return "\n".join([head, rule, *body])


def main():
    directory = pathlib.Path(sys.argv[1])
    rows = [summarize(key, records) for key, records in sorted(load(directory).items(), key=lambda kv: (
        ["batch", "leaf", "rate", "threads", "mixed"].index(kv[0][0]), kv[0][1], kv[0][2], kv[0][4],
        0 if kv[0][6] == "default" else int(kv[0][6])))]
    with open(directory / "summary.csv", "w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    json.dump(rows, open(directory / "summary.json", "w"), indent=1)

    batch = [r for r in rows if r["sweep"] == "batch"]
    # Break-even points, from the batch sweep: the smallest measured batch whose proof is smaller
    # than its signatures, and the smallest whose verification is faster than verifying them all.
    size_even = next((r["signatures"] for r in batch if r["proof_over_raw"] < 1), None)
    time_even = next((r["signatures"] for r in batch if r["verify_over_native"] < 1), None)
    # The same, interpolated: bytes and time a signature adds without aggregation.
    per_signature_us = statistics.median(r["native_per_signature_us"] for r in batch)
    lines = [f"# Aggregation campaign: {directory.name}", ""]
    meta = (directory / "meta.txt").read_text() if (directory / "meta.txt").exists() else ""
    for wanted in ("Model name", "started", "finished"):
        for line in meta.splitlines():
            if wanted in line:
                lines.append(f"- {line.strip()}")
                break
    lines += ["", "## Batch size (leaves of 512 signatures, fan-in 16, rate 1/2, all threads)", ""]
    common = [
        ("Signatures", lambda r: f"{r['signatures']:,}"),
        ("Leaves", lambda r: str(r["leaves"])),
        ("Proving, median s", lambda r: f"{r['prove_median_s']:.3f}"),
        ("p95 s", lambda r: f"{r['prove_p95_s']:.3f}"),
        ("sd / mean", lambda r: f"{r['prove_cv'] * 100:.1f}%"),
        ("Signatures / s", lambda r: f"{r['signatures_per_s']:.0f}"),
        ("Proof, bytes", lambda r: f"{r['proof_bytes_max']:,}"),
        ("Proof / raw signatures", lambda r: f"{r['proof_over_raw']:.3f}"),
        ("Verify, median ms", lambda r: f"{r['verify_median_ms']:.2f}"),
        ("Native verify, median ms", lambda r: f"{r['native_verify_median_ms']:.2f}"),
        ("Verify / native", lambda r: f"{r['verify_over_native']:.3f}"),
        ("Peak memory, GiB", lambda r: f"{r['peak_rss_gib']:.2f}"),
    ]
    lines.append(table(batch, common))
    lines += ["", f"- Smallest measured batch whose proof is smaller than its signatures: {size_even}.",
              f"- Smallest measured batch verified faster than its signatures one by one on one thread: {time_even}.",
              f"- Native verification: {per_signature_us:.1f} microseconds per signature (median over the sweep).", ""]
    for sweep, title, extra in (
        ("leaf", "Leaf size at 2,048 signatures", ("Leaf size", lambda r: f"{r['leaf']:,}")),
        ("rate", "Code rate at 512 signatures (log of the inverse rate)", ("Rate", lambda r: f"1/{2 ** r['leaf_rate']}")),
        ("threads", "Prover threads at 512 signatures", ("Threads", lambda r: r["threads"])),
        ("mixed", "4,096 signatures, leaves at rate 1/2 and nodes at rate 1/8",
         ("Rates", lambda r: f"1/{2 ** r['leaf_rate']}, 1/{2 ** r['node_rate']}")),
    ):
        part = [r for r in rows if r["sweep"] == sweep]
        if sweep in ("leaf", "rate", "threads"):
            # The sweep's reference point lives in the batch sweep.
            reference = [r for r in batch if r["signatures"] == (2048 if sweep == "leaf" else 512)]
            part = sorted(part + reference, key=lambda r: (r["leaf"], r["leaf_rate"],
                                                           99 if r["threads"] == "default" else int(r["threads"])))
        if part:
            lines += [f"## {title}", "", table(part, [extra, *common[2:]]), ""]
    (directory / "summary.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
