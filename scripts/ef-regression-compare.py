#!/usr/bin/env python3
"""Compares runs of `ef-regression.sh` against the baseline run.

Usage: ef-regression-compare.py <data/ef dir> <baseline label> <label>...

One test of the runner is one fixture file. The verdicts come from the parts of the log that
libtest prints after the run (the `failures:` list of names and the `test result:` totals), not
from the per-test lines, which interleave with panic output when tests run in parallel. The set of
fixture files is the baseline's, which passes them all.

Prints, per label and per fixture directory (`for_<fork>`), how many files pass and fail, and
groups the failures by the first error the runner reported for them. Writes comparison.json.
"""
import json
import re
import sys
from collections import Counter, defaultdict


def names_of_baseline(directory, label):
    return [line.rstrip("\n").split("\t", 1)[1].strip() for line in open(f"{directory}/{label}.tsv")]


def parse_log(path):
    text = open(path, errors="replace").read()
    totals = [m for m in re.finditer(r"^test result: \w+\. (\d+) passed; (\d+) failed", text, re.M)
              if int(m.group(1)) + int(m.group(2)) > 0]
    passed, failed_count = (int(totals[-1].group(1)), int(totals[-1].group(2))) if totals else (0, 0)
    failed = set()
    sections = [m.start() for m in re.finditer(r"^failures:$", text, re.M)]
    if sections:
        for line in text[sections[-1]:].splitlines()[1:]:
            if not line.startswith("    "):
                if line.strip():
                    break
                continue
            failed.add(line.strip())
    # The first failures section holds each failing test's output.
    causes = {}
    if len(sections) >= 2:
        body = text[sections[0]:sections[-1]]
        for block in re.split(r"^---- ", body, flags=re.M)[1:]:
            name, _, output = block.partition(" ----\n")
            causes[name.strip()] = classify(output)
    return passed, failed_count, failed, causes


CAUSES = [
    (r"WitnessesHashNotPresent|ProofHashNotPresent|HashNotPresent", "the fixture's header lacks the proposal's commitment"),
    (r"TransactionsRootNotMatch", "transactions root: the frame transaction's encoding differs"),
    (r"expects_rlp_exception|expects_invalid", "the fixture expects another rejection reason for an invalid frame transaction"),
    (r"GasUsedMismatch", "gas used differs"),
    (r"assertion `left == right` failed", "genesis header differs: the proposal adds a header field"),
    (r"ReceiptsRootMismatch|StateRootMismatch|PostState|post state", "post-state or receipts differ"),
    (r"InvalidBlock|InvalidHeader|InvalidTransaction", "a block the fixture holds valid was rejected"),
]


def classify(output):
    head = output[:4000]
    for pattern, label in CAUSES:
        if re.search(pattern, head):
            return label
    return "other"


def group(name):
    match = re.search(r"(for_[a-z0-9]+|legacy)", name)
    return match.group(1) if match else "other"


def main():
    directory, baseline_label, *labels = sys.argv[1:]
    universe = names_of_baseline(directory, baseline_label)
    report = {}
    for label in [baseline_label, *labels]:
        passed, failed_count, failed, causes = parse_log(f"{directory}/{label}.log")
        unknown = failed - set(universe)
        rows = defaultdict(lambda: {"files": 0, "pass": 0, "fail": 0})
        by_cause = defaultdict(Counter)
        for name in universe:
            row = rows[group(name)]
            row["files"] += 1
            if name in failed:
                row["fail"] += 1
                by_cause[group(name)][causes.get(name, "other")] += 1
            else:
                row["pass"] += 1
        consistent = passed + failed_count == len(universe) and failed_count == len(failed) and not unknown
        report[label] = {
            "commit": open(f"{directory}/{label}.commit").read().strip(),
            "passed": passed, "failed": failed_count, "consistent_with_log_totals": consistent,
            "groups": dict(sorted(rows.items())),
            "failure_causes": {g: dict(c.most_common()) for g, c in sorted(by_cause.items())},
            "failed_files": sorted(failed),
        }
        print(f"## {label} ({report[label]['commit'][:9]}): {passed} pass, {failed_count} fail"
              f"{'' if consistent else '  [totals and lists disagree]'}")
        print("| Fixtures | Files | Pass | Fail | First error of the failing files |")
        print("|---|---:|---:|---:|---|")
        earlier = {"files": 0, "pass": 0, "fail": 0}
        for name, row in sorted(rows.items()):
            if name in ("for_bogota", "for_amsterdamtobogotaattime15k"):
                cause = "; ".join(f"{k}: {v}" for k, v in by_cause[name].most_common(4))
                print(f"| {name} | {row['files']} | {row['pass']} | {row['fail']} | {cause} |")
            else:
                for key in earlier:
                    earlier[key] += row[key]
        print(f"| every earlier fork and transition | {earlier['files']} | {earlier['pass']} | {earlier['fail']} | |")
        print()
    json.dump(report, open(f"{directory}/comparison.json", "w"), indent=1)


if __name__ == "__main__":
    main()
