#!/usr/bin/env python3
"""Component-level breakdown of the lines a branch changes against a base.

Usage:
    complexity.py <repo> <base> <head> [--label NAME] [--exclude PATHSPEC ...] [--json OUT]

Every added line is attributed to the file and, in the few files that mix
several protocol responsibilities, to the function that encloses it in the
head revision. Every deleted line is attributed the same way in the base
revision. Lines inside a `#[cfg(test)]` module of a production file count as
tests. The classification rules are the tables below: they are the whole
method, so a reader can disagree with a rule and recompute.

Components follow the list of the experiment's brief. "Category" separates
production code, tests, documentation, generated or lock files, and tooling
that is not part of the client.
"""
import argparse
import json
import re
import subprocess
import sys
from collections import defaultdict

# ---------------------------------------------------------------- categories

GENERATED = re.compile(r"(^|/)Cargo\.lock$|\.lock$|(^|/)fixtures/|\.snap$|testdata/")
DOCS = re.compile(r"(^|/)docs/|\.md$")
TESTS = re.compile(r"^test/|(^|/)tests/|_tests?\.rs$|(^|/)benches/")
TOOLING = re.compile(r"^tooling/")
BUILD = re.compile(r"(^|/)Cargo\.toml$|rust-toolchain\.toml$|Dockerfile$|\.ya?ml$|Makefile$")

# ------------------------------------------------- components by file path
# First match wins.
PATH_RULES = [
    (r"^crates/common/crypto/|^crates/crypto/", "Cryptographic integration"),
    (r"^crates/blockchain/dependency_witnesses\.rs$|^crates/blockchain/claim_witnesses\.rs$"
     r"|^crates/blockchain/aggregate_proof\.rs$|^crates/blockchain/dependency_proof\.rs$"
     r"|^crates/vm/claims\.rs$|^crates/vm/levm/src/claims\.rs$", "Block validation"),
    (r"^crates/blockchain/error\.rs$|^crates/common/errors\.rs$|^crates/vm/levm/src/errors\.rs$", "Other (error types)"),
    (r"^crates/vm/levm/src/precompiles\.rs$", "EVM, opcodes and precompiles"),
    (r"^crates/vm/", "EVM, opcodes and precompiles"),
    (r"^crates/networking/p2p/", "P2P networking"),
    (r"^crates/networking/rpc/engine/|^crates/networking/rpc/types/payload\.rs$", "Engine API"),
    (r"^crates/networking/rpc/", "RPC (submission and queries)"),
    (r"^crates/blockchain/mempool\.rs$", "Mempool"),
    (r"^crates/blockchain/payload\.rs$", "Block construction"),
    (r"^crates/blockchain/metrics/", "Other (metrics)"),
    (r"^crates/common/types/block\.rs$|^crates/common/types/genesis\.rs$|^crates/common/serde_utils\.rs$"
     r"|^crates/storage/", "Block format and commitments"),
    (r"^crates/common/types/receipt\.rs$", "Transaction types and serialization"),
    (r"^crates/common/validation\.rs$", "Block validation"),
    (r"^crates/guest-program/", "Other (stateless guest)"),
    (r"^crates/l2/", "Other (L2 code touched)"),
    (r"^cmd/", "Other (CLI and node wiring)"),
]

# ------------------------------- components by enclosing function, per file
# For files that mix responsibilities. First matching regex on the function
# name wins; the last entry is the file's default.
FUNCTION_RULES = {
    "crates/common/types/transaction.rs": [
        (r"validate_static|validate_prefix|validation_prefix|validate_claim|validate_proof", "Transaction validation"),
        (r"gas|cost|floor|fee_budget|tokens", "Transaction validation"),
        (r"dependenc|witness|wrapper|ProofWrapper|block_dep", "Block format and commitments"),
        (r".*", "Transaction types and serialization"),
    ],
    "crates/blockchain/blockchain.rs": [
        (r"validate_transaction|add_.*to_pool|add_dependency|add_transaction|revalidat|simulate|mempool|p2p_transaction|"
         r"wrapper|pooled", "Mempool"),
        (r"build_payload|fill_|payload", "Block construction"),
        (r"add_block|execute_block|validate_block|import|store_block|witness|dependency|claim|proof", "Block validation"),
        (r".*", "Other (blockchain.rs)"),
    ],
}

ITEM = re.compile(r"^\s*(?:pub(?:\([^)]*\))?\s+)?(?:async\s+)?(?:const\s+)?(?:unsafe\s+)?"
                  r"(fn|struct|enum|impl|trait|mod|const|static|type)\s+([A-Za-z0-9_<>:' ,&]+)")


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=False).stdout


def enclosing_items(text):
    """For each line number (1-based), the name of the innermost `fn` (or the item) that encloses it,
    and whether it sits inside a `#[cfg(test)]` module."""
    names, in_test = {}, {}
    stack = []  # (kind, name, depth_at_open, is_test)
    depth = 0
    pending_test = False
    pending = None
    for number, line in enumerate(text.split("\n"), 1):
        stripped = line.strip()
        if stripped.startswith("#[cfg(test)]"):
            pending_test = True
        m = ITEM.match(line)
        if m and not stripped.startswith("//"):
            pending = (m.group(1), m.group(2).strip(), pending_test)
            if m.group(1) != "mod":
                pending_test = pending_test and False
        fn_name = next((n for k, n, _, _ in reversed(stack) if k == "fn"), None)
        if fn_name is None and pending and pending[0] == "fn":
            fn_name = pending[1]
        item_name = fn_name or (stack[-1][1] if stack else (pending[1] if pending else ""))
        names[number] = item_name
        in_test[number] = any(t for _, _, _, t in stack) or bool(pending and pending[2])
        opens, closes = line.count("{"), line.count("}")
        if opens and pending:
            stack.append((pending[0], pending[1], depth, pending[2] or any(t for _, _, _, t in stack)))
            if pending[0] == "mod":
                pending_test = False
            pending = None
        elif stripped.endswith(";") and pending:
            pending = None
            pending_test = False
        depth += opens - closes
        while stack and depth <= stack[-1][2]:
            stack.pop()
    return names, in_test


def category(path):
    if GENERATED.search(path):
        return "generated or lock"
    if DOCS.search(path):
        return "documentation"
    if TOOLING.search(path):
        return "tooling"
    if TESTS.search(path):
        return "tests"
    if BUILD.search(path):
        return "build configuration"
    return "production"


def component(path, function):
    rules = FUNCTION_RULES.get(path)
    if rules:
        for pattern, name in rules:
            if re.search(pattern, function or ""):
                return name
    for pattern, name in PATH_RULES:
        if re.search(pattern, path):
            return name
    return "Other"


def changed_lines(repo, base, head, excludes):
    """Yield (path, side, line_number) for every added ('+', numbered in head) and deleted ('-', in base) line."""
    spec = ["--", "."] + [f":(exclude){e}" for e in excludes]
    diff = git(repo, "diff", "-U0", "--no-color", "--no-renames", base, head, *spec)
    path = None
    for line in diff.split("\n"):
        if line.startswith("+++ "):
            new = line[4:]
            path_new = None if new == "/dev/null" else new[2:]
        elif line.startswith("--- "):
            old = line[4:]
            path_old = None if old == "/dev/null" else old[2:]
        elif line.startswith("@@"):
            m = re.match(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", line)
            old_start, old_count = int(m.group(1)), int(m.group(2) or 1)
            new_start, new_count = int(m.group(3)), int(m.group(4) or 1)
            for i in range(old_count):
                yield path_old or path_new, "-", old_start + i
            for i in range(new_count):
                yield path_new or path_old, "+", new_start + i


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("repo")
    parser.add_argument("base")
    parser.add_argument("head")
    parser.add_argument("--label", default="")
    parser.add_argument("--exclude", action="append", default=[])
    parser.add_argument("--json")
    args = parser.parse_args()

    cache = {}

    def items(rev, path):
        key = (rev, path)
        if key not in cache:
            text = git(args.repo, "show", f"{rev}:{path}") if path.endswith(".rs") else ""
            cache[key] = enclosing_items(text) if text else ({}, {})
        return cache[key]

    table = defaultdict(lambda: [0, 0])  # (category, component) -> [added, deleted]
    files = defaultdict(lambda: [0, 0])
    for path, side, number in changed_lines(args.repo, args.base, args.head, args.exclude):
        rev = args.head if side == "+" else args.base
        names, in_test = items(rev, path)
        cat = category(path)
        if cat == "production" and in_test.get(number):
            cat = "tests"
        comp = component(path, names.get(number, "")) if cat in ("production", "tests") else "-"
        slot = 0 if side == "+" else 1
        table[(cat, comp)][slot] += 1
        files[path][slot] += 1

    rows = [
        {"category": cat, "component": comp, "added": a, "deleted": d, "changed": a + d}
        for (cat, comp), (a, d) in sorted(table.items())
    ]
    totals = defaultdict(lambda: [0, 0])
    for row in rows:
        totals[row["category"]][0] += row["added"]
        totals[row["category"]][1] += row["deleted"]
    out = {
        "label": args.label,
        "repo": args.repo,
        "base": git(args.repo, "rev-parse", args.base).strip(),
        "head": git(args.repo, "rev-parse", args.head).strip(),
        "excluded": args.exclude,
        "rows": rows,
        "totals": {cat: {"added": a, "deleted": d, "changed": a + d} for cat, (a, d) in sorted(totals.items())},
        "files": {p: {"added": a, "deleted": d} for p, (a, d) in sorted(files.items())},
    }
    if args.json:
        with open(args.json, "w") as handle:
            json.dump(out, handle, indent=1)
    print(f"# {args.label or args.head}  ({out['base'][:9]}..{out['head'][:9]})")
    print("| Category | Component | Added | Deleted | Changed |")
    print("|---|---|---:|---:|---:|")
    for row in rows:
        print(f"| {row['category']} | {row['component']} | {row['added']} | {row['deleted']} | {row['changed']} |")
    for cat, t in out["totals"].items():
        print(f"| **{cat} total** | | **{t['added']}** | **{t['deleted']}** | **{t['changed']}** |")


if __name__ == "__main__":
    sys.exit(main())
