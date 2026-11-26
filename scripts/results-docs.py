#!/usr/bin/env python3
"""Writes RESULTS.md and COMMITS.md at the root of the experiment repository.

Usage: results-docs.py <experiment dir> <ethrex clone> <ethlambda clone>

RESULTS.md holds the comparative tables, rebuilt from the recorded data. COMMITS.md lists every
commit and tree that the experiment measured, counted or tested, read from the two git clones
(which must have the experiment's branches), with a permanent link for each.
"""
import json
import os
import subprocess
import sys

MIB = 1 << 20
ORDER = ["base-m0", "a1-m1", "a2-m1", "a3-m1", "a4-m1", "a1-m2", "a2-m2", "a3-m2", "a4-m2"]
NAMES = {"base-m0": "Baseline (secp256k1)", "a1-m1": "Alternative 1, milestone 1", "a2-m1": "Alternative 2, milestone 1",
         "a3-m1": "Alternative 3, milestone 1", "a4-m1": "Alternative 4, milestone 1", "a1-m2": "Alternative 1, milestone 2",
         "a2-m2": "Alternative 2, milestone 2", "a3-m2": "Alternative 3, milestone 2", "a4-m2": "Alternative 4, milestone 2"}
WORKLOADS = [("transfer", "Transfer"), ("contract_call", "Contract call (one storage write)"), ("two_claims", "Two signatures per transaction")]


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True).stdout.strip()


def table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" if i == 0 else "---:" for i in range(len(headers))) + "|"]
    return "\n".join(out + ["| " + " | ".join(str(c) for c in row) + " |" for row in rows])


def n(value, digits=0):
    return "n/a" if value is None else f"{value:,.{digits}f}"


def st(row, key, unit, digits):
    if row is None or row[f"{key}_median_{unit}"] is None:
        return "n/a"
    return f"{row[f'{key}_median_{unit}']:,.{digits}f} ({row[f'{key}_p95_{unit}']:,.{digits}f}; {row[f'{key}_sd_{unit}']:,.{digits}f})"


def regression_summary(text):
    """The comparison script's output with the run labels spelled out and its headings one level down."""
    for label, name in sorted(NAMES.items(), key=lambda item: -len(item[0])):
        key = "base" if label == "base-m0" else label
        text = text.replace(f"## {key} (", f"### {name} (commit ")
    return text.strip()


def results(exp, out):
    summary = json.load(open(os.path.join(exp, "data/life-office-4/summary.json")))
    rows = summary["rows"]
    pick = lambda label, workload, size, threads="default": next(
        (r for r in rows if r["label"] == label and r["workload"] == workload and r["n"] == size
         and str(r["rayon_num_threads"]) == threads), None)
    md = ["# Results", "",
          "Every table is built from the recorded data by `scripts/results-docs.py`; no number is typed by hand.",
          "Lifecycle measurements: one machine (see METHODOLOGY.md), block gas limit 200,000,000, 30 timed iterations",
          "after 3 warm-up iterations at every block size. Times are given as median (95th percentile; standard",
          "deviation). Milestone 1 runs at the Hegotá fork, milestone 2 at IStar. Each alternative runs under its own",
          "proposal's provisional constants; nothing is normalized across alternatives.", ""]
    for workload, title in WORKLOADS:
        md += [f"## {title}", "", "### The fullest block the builder makes", ""]
        body = []
        for label in ORDER:
            r = pick(label, workload, "max")
            if r:
                body.append([NAMES[label], r["fork"], n(r["included"]), n(r["gas_limited_transactions"]), r["stopped_by"],
                             n(r["gas_per_tx"]), f"{100 * r['block_gas_used'] / 200_000_000:.1f}%", n(r["block_total_bytes"]),
                             n(r["block_witness_bytes"]), n(r["block_aggregate_proof_bytes"]), f"{r['block_total_bytes'] / MIB:.3f}",
                             n(r["block_bytes_per_tx"]), f"{r['pool_bytes_for_included'] / MIB:.3f}"])
        md += [table(["", "Fork", "Transactions included", "The gas limit alone admits (computed)", "What stopped the builder", "Gas per transaction",
                      "Block gas used", "Block, bytes", "of which signatures beside the transactions", "of which aggregate proof", "Block, MiB",
                      "Block bytes per transaction", "Peer form of those transactions, MiB (computed)"], body), "",
               "Signatures beside the transactions are the witnesses a block carries outside its transactions. On Alternative 2",
               "the signature is inside the transaction (7,740 bytes each at milestone 1), so that column is 0 there. The pool",
               "column is the bytes peers exchange for the included transactions; it does not change at milestone 2 because",
               "pooled transactions keep their signatures.", "",
               "### Times at the fullest block", ""]
        body = []
        for label in ORDER:
            r = pick(label, workload, "max")
            if r:
                body.append([NAMES[label], n(r["included"]), st(r, "admission_rpc", "us", 1), st(r, "admission_peer", "us", 1),
                             st(r, "build", "ms", 2), st(r, "add_block", "ms", 2), st(r, "pipeline", "ms", 2),
                             st(pick(label, workload, "max", "1"), "pipeline", "ms", 2), r["iterations"]])
        md += [table(["", "Transactions", "Admission by RPC, µs per transaction", "Admission from a peer, µs per transaction",
                      "Block construction, ms", "Import, sequential path, ms", "Import, pipeline, all threads (32), ms",
                      "Import, pipeline, one execution thread, ms", "Iterations"], body), "", "### One transaction", ""]
        body = []
        for label in ORDER:
            r = pick(label, workload, "1")
            if r:
                body.append([NAMES[label], n(r["tx_canonical_bytes"]), n(r["tx_bytes_beside"]), n(r["rpc_bytes"]), n(r["peer_bytes"]),
                             n(r["announcement_bytes"]), n(r["signatures_per_tx"]), n(r["gas_per_tx"]), n(r["tx_gas_reserved"]),
                             n(r["block_total_bytes"]), n(r["empty_block_bytes"])])
        md += [table(["", "Canonical transaction, bytes", "Signature bytes beside it", "Submitted by RPC, bytes", "Between peers, bytes",
                      "Announcement, bytes", "Signatures", "Gas used", "Gas the builder reserves", "Block with this one transaction, bytes",
                      "Empty block, bytes"], body), "", "### By block size", ""]
        body = []
        for label in ORDER:
            for size in ("1", "16", "64", "128", "256", "max"):
                r = pick(label, workload, size)
                if r:
                    body.append([NAMES[label], size, n(r["included"]), n(r["block_total_bytes"]), n(r["block_aggregate_proof_bytes"]),
                                 n(r["block_gas_used"]), n(r["build_median_ms"], 2), n(r["add_block_median_ms"], 2),
                                 n(r["pipeline_median_ms"], 2), n(r["admission_rpc_median_us"], 1)])
        md += [table(["", "Block size asked", "Included", "Block, bytes", "of which aggregate proof", "Block gas used",
                      "Construction, ms", "Import, sequential, ms", "Import, pipeline, ms", "Admission by RPC, µs per transaction"], body), ""]
    md += ["## Milestone 1 beside milestone 2 (transfer, the fullest block)", ""]
    body = []
    for a in ("a1", "a2", "a3", "a4"):
        one, two = pick(f"{a}-m1", "transfer", "max"), pick(f"{a}-m2", "transfer", "max")
        ratio = lambda key: f"{two[key] / one[key]:.2f}x"
        body.append([f"Alternative {a[1]}", f"{n(one['included'])} -> {n(two['included'])} ({ratio('included')})",
                     f"{n(one['gas_per_tx'])} -> {n(two['gas_per_tx'])}",
                     f"{100 * one['block_gas_used'] / 2e8:.1f}% -> {100 * two['block_gas_used'] / 2e8:.1f}%",
                     f"{one['block_total_bytes'] / MIB:.2f} -> {two['block_total_bytes'] / MIB:.2f} MiB ({ratio('block_total_bytes')})",
                     f"{n(one['block_bytes_per_tx'])} -> {n(two['block_bytes_per_tx'])}",
                     f"{n(one['build_median_ms'], 1)} -> {n(two['build_median_ms'], 1)}",
                     f"{n(one['add_block_median_ms'], 1)} -> {n(two['add_block_median_ms'], 1)}",
                     f"{n(one['pipeline_median_ms'], 1)} -> {n(two['pipeline_median_ms'], 1)}",
                     f"{n(one['admission_rpc_median_us'], 1)} -> {n(two['admission_rpc_median_us'], 1)}"])
    md += [table(["", "Transactions in the block", "Gas per transaction", "Block gas used", "Block size", "Block bytes per transaction",
                  "Construction, ms", "Import, sequential, ms", "Import, pipeline, ms", "Admission by RPC, µs"], body), ""]
    if summary.get("does_not_fit"):
        md += ["## Block sizes that do not fit", "",
               "A fixed size the block cannot hold is recorded, not measured; the fullest block is the `max` row.", ""]
        md += [f"- {NAMES.get(label, label)}, `{workload}`, {size} transactions asked: the builder includes {included}"
               for label, workload, size, included in summary["does_not_fit"]] + [""]
    life = open(os.path.join(exp, "data/life-office-4/summary.md")).read()
    if "## Verification micro-benchmark" in life:
        micro = life[life.index("## Verification micro-benchmark"):]
        micro = micro.split("## Block sizes that do not fit")[0].split("## Not supported")[0]
        md += [micro.strip(), ""]
    md += ["## Standalone aggregation benchmark (the prover alone)", "",
           "The measurement host. Proving a batch of n leanSPHINCS signatures as a tree of leaves and nodes, then verifying",
           "the proof; `Native verify` is verifying the n signatures one by one on one thread.", ""]
    agg = open(os.path.join(exp, "data/agg-office-4/summary.md")).read()
    md += [agg[agg.index("## Batch size"):].strip().replace("\n## ", "\n### "), ""]
    md[-2] = "### " + md[-2][3:] if md[-2].startswith("## ") else md[-2]
    md += ["### The second host", "", open(os.path.join(exp, "data/agg-hosts.md")).read().split("\n", 2)[2].strip(), ""]
    md += ["## Lines of code", "",
           "Lines added / deleted, attributed to a component by file and, in two files that mix responsibilities, by",
           "enclosing function (`scripts/complexity.py`). Milestone 1 is counted against the commit that bumps the Rust",
           "toolchain (a prerequisite common to the four); milestone 2 against the milestone-1 tree, with the measurement",
           "harness excluded and the commit that adds the IStar fork subtracted.", "",
           open(os.path.join(exp, "report/generated/tables-complexity.md")).read().strip(), ""]
    body = []
    for a in ("a1", "a2", "a3", "a4"):
        fork = json.load(open(os.path.join(exp, f"data/complexity/{a}-istar-fork.json")))["totals"]
        m1 = json.load(open(os.path.join(exp, f"data/complexity/{a}-m1.json")))["totals"]["production"]
        m2 = json.load(open(os.path.join(exp, f"data/complexity/{a}-m2.json")))["totals"]["production"]
        body.append([f"Alternative {a[1]}", f"+{m1['added']:,} / -{m1['deleted']:,}", f"+{m2['added']:,} / -{m2['deleted']:,}",
                     f"{m1['added'] + m2['added']:,}",
                     f"+{fork.get('production', {}).get('added', 0)} / -{fork.get('production', {}).get('deleted', 0)}",
                     f"+{fork.get('tests', {}).get('added', 0)} / -{fork.get('tests', {}).get('deleted', 0)}"])
    md += ["#### Totals of production code, and the IStar fork commit apart", "",
           table(["", "Milestone 1", "Milestone 2", "Added, both milestones", "IStar fork commit, production", "IStar fork commit, tests"], body), ""]
    md += ["## Execution-spec regression runs", "",
           "The blockchain fixtures ethrex's runner ships (`tests@v21.0.0` and `tests-bogota-devnet@v2.0.0`), one test per",
           "fixture file. The baseline passes all of them.", "",
           regression_summary(open(os.path.join(exp, "data/ef/summary.md")).read()), ""]
    open(os.path.join(out, "RESULTS.md"), "w").write("\n".join(md))

GITHUB = "https://github.com/lambdaclass"

# The branches of each repository that are published. A commit gets a link when one of them holds it.
PUBLISHED = {
    "ethrex": ["bogota-devnet-2", "pq-el-devnet-0", "pqx-base", "eip-8504-proof-frames", "eip-8141-proof-frames",
               "eip-8141-leansphincs-signature-list", "eip-8141-segregated-claims"],
    "ethlambda": ["main", "pq-el-devnet-0", "eip-8504-proof-frames", "eip-8141-proof-frames",
                  "eip-8141-leansphincs-signature-list", "eip-8141-segregated-claims"],
}


def holds(repo, ref, commit):
    return subprocess.run(["git", "-C", repo, "merge-base", "--is-ancestor", commit, ref],
                          capture_output=True).returncode == 0


def published(repo_name, repo, commit):
    """Whether a published branch, as the clone last fetched it, holds the commit."""
    return any(holds(repo, f"origin/{branch}", commit) for branch in PUBLISHED[repo_name])


def link(repo_name, repo, commit, text=None, kind="commit"):
    text = f"`{text or commit}`"
    return f"[{text}]({GITHUB}/{repo_name}/{kind}/{commit})" if published(repo_name, repo, commit) else text

# (what, branch that holds it, revision, note)
COMMITS = {
    "ethrex": [
        ("Baseline", "bogota-devnet-2", "c9d292a49", "the branch every alternative starts from; regression run of the baseline"),
        ("Rust toolchain 1.97.1, common prerequisite", "eip-8504-proof-frames", "f3aac51f9", "base of the milestone-1 line counts of Alternatives 1, 3 and 4"),
        ("Rust toolchain 1.97.1, same tree", "eip-8141-proof-frames", "9cfa8b997", "base of the milestone-1 line count of Alternative 2"),
        ("Baseline with the harness", "pqx-base", "6cf389db7", "**measured** as the baseline"),
        ("Alternative 1, milestone 1, implementation", "eip-8504-proof-frames", "897a4fc9e", "head of the milestone-1 line count; regression run"),
        ("Alternative 1, milestone 1, with the harness", "eip-8504-proof-frames", "1b8a96a44", "**measured** for milestone 1"),
        ("Alternative 1, the IStar fork", "eip-8504-proof-frames", "eb4b67bad", "reported apart from the proposal"),
        ("Alternative 1, milestone 2", "eip-8504-proof-frames", "4bf8a36b8", "branch tip; **measured** for milestone 2"),
        ("Alternative 2, milestone 1, implementation", "eip-8141-proof-frames", "f9256461a", "head of the milestone-1 line count; regression run"),
        ("Alternative 2, milestone 1, with the harness", "eip-8141-proof-frames", "af1dc7586", "**measured** for milestone 1"),
        ("Alternative 2, the IStar fork", "eip-8141-proof-frames", "cb9d8f676", "reported apart from the proposal"),
        ("Alternative 2, milestone 2", "eip-8141-proof-frames", "a696cc0dc", "branch tip; **measured** for milestone 2"),
        ("Alternative 3, milestone 1, implementation", "eip-8141-leansphincs-signature-list", "24d7d20cf", "head of the milestone-1 line count; regression run"),
        ("Alternative 3, milestone 1, with the harness", "eip-8141-leansphincs-signature-list", "ba032e307", "**measured** for milestone 1"),
        ("Alternative 3, the IStar fork", "eip-8141-leansphincs-signature-list", "d287a35e2", "reported apart from the proposal"),
        ("Alternative 3, milestone 2", "eip-8141-leansphincs-signature-list", "344010967", "branch tip; **measured** for milestone 2"),
        ("Alternative 4, milestone 1, implementation", "eip-8141-segregated-claims", "cec632319", "head of the milestone-1 line count; regression run"),
        ("Alternative 4, milestone 1, with the harness", "eip-8141-segregated-claims", "4e36b45f5", "**measured** for milestone 1"),
        ("Alternative 4, the IStar fork", "eip-8141-segregated-claims", "d571e66d7", "reported apart from the proposal"),
        ("Alternative 4, milestone 2", "eip-8141-segregated-claims", "95da93b97", "branch tip; **measured** for milestone 2"),
    ],
    "ethrex working branches": [
        ("Alternative 1, milestone 2", "pqx-a1-m2", "e9ace61cb", "regression run of milestone 2; same tree as `4bf8a36b8`"),
        ("Alternative 2, milestone 2", "pqx-a2-m2", "3aeb032df", "regression run of milestone 2; same tree as `a696cc0dc`"),
        ("Alternative 3, milestone 2", "pqx-a3-m2", "44d698aa4", "regression run of milestone 2; same tree as `344010967`"),
        ("Alternative 4, milestone 2", "pqx-a4-m2", "3b21a4d25", "regression run of milestone 2; HEAD when the measured milestone-2 tree was copied; same tree as `95da93b97`"),
        ("Alternative 1, the IStar fork", "pqx-a1-m2", "d55b54947", "commit on which the fork's lines were counted; same patch as `eb4b67bad`"),
        ("Alternative 2, the IStar fork", "pqx-a2-m2", "57c26b17f", "commit on which the fork's lines were counted; same patch as `cb9d8f676`"),
        ("Alternative 3, the IStar fork", "pqx-a3-m2", "ee703f6f1", "commit on which the fork's lines were counted; same patch as `d287a35e2`"),
        ("Alternative 4, the IStar fork", "pqx-a4-m2", "0de02f663", "commit on which the fork's lines were counted; same patch as `d571e66d7`"),
    ],
    "ethlambda": [
        ("Base of every count", "main", "30ad953c", "the commit the consensus-client changes are counted against"),
        ("Alternatives 1 and 3, milestone 1: the witness list", "eip-8504-proof-frames", "7aef8bd7", "also the tip of `pq-el-devnet-0`"),
        ("Decoding of the payload by epoch", "eip-8504-proof-frames", "a09a4b6f", "charged to no alternative"),
        ("Alternatives 1 and 3, milestone 2: the proof field replaces the list", "eip-8504-proof-frames", "ff97b3fc", ""),
        ("Alternatives 1 and 3, branch tip", "eip-8504-proof-frames", "94311244", "names the epoch after IStar; `eip-8141-leansphincs-signature-list` is the same commit"),
        ("Alternative 2, milestone 2: the proof field", "eip-8141-proof-frames", "be5ff387", "no consensus change at milestone 1"),
        ("Alternative 2, branch tip", "eip-8141-proof-frames", "9d66ae10", "names the epoch after IStar"),
        ("Alternative 4, milestone 1: one opaque byte list", "eip-8141-segregated-claims", "44ecfb32", "branch tip; no further change at milestone 2"),
        ("Alternative 1, milestone 2, variant that appends the proof and keeps the list", "pqx-cl-a1-m2-append", "2f5c789b", "built for comparison; departs from EIP-8288; not published"),
        ("That variant, branch tip", "pqx-cl-a1-m2-append", "70d6159c", "names the epoch after IStar; not published"),
    ],
}


def commits(exp, ethrex, ethlambda, out):
    md = ["# Commits, trees and revisions", "",
          "Every commit below is signed. A commit that is published in `lambdaclass/ethrex` or `lambdaclass/ethlambda`",
          "has a link, and the link is permanent: it names the commit, not a branch. The branches were pushed as they",
          "were measured, without rebasing, squashing or amending. A hash without a link is a commit of a local working",
          "branch that is not published; each has a published commit with the same tree or the same patch, named beside it.", ""]
    for section, repo_name, repo in (("ethrex", "ethrex", ethrex), ("ethrex working branches", "ethrex", ethrex),
                                     ("ethlambda", "ethlambda", ethlambda)):
        title = {"ethrex": "ethrex (`lambdaclass/ethrex`)",
                 "ethrex working branches": "ethrex, working branches",
                 "ethlambda": "ethlambda (`lambdaclass/ethlambda`)"}[section]
        md += [f"## {title}", ""]
        if section == "ethrex working branches":
            md += ["The final branches were built by replaying the commits of these working branches in a linear history.",
                   "The tips of the working branches have the same trees as the tips of the final branches, and each fork",
                   "commit here has the same patch as the fork commit of the final branch. Some runs recorded the working",
                   "commit, which is why the hashes are listed. These branches are not published.", ""]
        body = []
        for what, branch, short, note in COMMITS[section]:
            full = git(repo, "rev-parse", f"{short}^{{commit}}")
            tree = git(repo, "rev-parse", f"{short}^{{tree}}")
            assert len(full) == 40 and len(tree) == 40, (section, short)
            ref = "origin/" + branch if branch in ("main", "bogota-devnet-2") else branch
            assert holds(repo, ref, full), f"{short} is not on {branch}"
            body.append([what, f"`{branch}`", link(repo_name, repo, full),
                         link(repo_name, repo, full, text=tree, kind="tree"), note])
        md += [table(["What", "Branch that holds it", "Commit", "Tree (link: the files at that commit)", "Role"], body).replace("---:", "---"), ""]
    md += ["One branch per alternative holds both milestones: the Hegotá block (milestone 1), then the aggregation",
           "module, the IStar fork and the block with one aggregate proof (milestone 2). Milestone 1 is measured at the",
           "commit that adds the harness to the milestone-1 implementation, milestone 2 at the tip.", "",
           "## Trees that were measured", "",
           "`scripts/push-source.sh` copies a working tree to the measurement host and records its git tree hash",
           "(`data/runs/*.source.txt`). The milestone-2 trees of Alternatives 1, 2 and 3 were copied from the branch tips;",
           "Alternative 4's was copied from its working branch, whose tree is the same as the tip's.", ""]
    body = []
    for label in ORDER:
        key = "base" if label == "base-m0" else label
        path = os.path.join(exp, "data/runs", f"{key}.source.txt")
        facts = dict(line.split("=", 1) for line in open(path).read().splitlines() if "=" in line)
        assert git(ethrex, "rev-parse", facts["head"] + "^{tree}") == facts["measured_tree"], label
        body.append([NAMES[label], link("ethrex", ethrex, facts["head"]), f"`{facts['measured_tree']}`",
                     facts["uncommitted_paths"], facts["copied"]])
    md += [table(["What", "HEAD when copied", "Tree measured", "Uncommitted paths", "Copied"], body).replace("---:", "---"), "",
           "For every row the tree measured is the tree of the commit (checked when this file is written).", "",
           "## Cryptographic library", "",
           "leanVM, revision [`92a97c919b2f2d6fe09853090b6b23f781ecec07`](https://github.com/leanEthereum/leanVM/tree/92a97c919b2f2d6fe09853090b6b23f781ecec07):",
           "its `lean_sphincs` crate for native verification (milestone 1) and its `lean_vm` crate with the experimental",
           "prover for aggregation (milestone 2). The same revision on every branch and in `aggbench/`.", "",
           "## Harness files (identical on every branch that carries the harness)", ""]
    import hashlib
    md += [table(["File", "SHA-256"], [[f"`{f}`", "`" + hashlib.sha256(open(os.path.join(exp, 'harness', f), 'rb').read()).hexdigest() + "`"]
                                         for f in ("lifecycle.rs", "checks.rs", "mod.rs")]).replace("---:", "---"), "",
           "## Specifications", "",
           "The revisions that the report cites, their permanent links, and which snapshots this repository holds, are in",
           "[`specs/README.md`](specs/README.md).", ""]
    open(os.path.join(out, "COMMITS.md"), "w").write("\n".join(md))


def main():
    exp, ethrex, ethlambda = sys.argv[1:4]
    results(exp, exp)
    commits(exp, ethrex, ethlambda, exp)
    print("RESULTS.md and COMMITS.md written to", exp)


if __name__ == "__main__":
    main()
