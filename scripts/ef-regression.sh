#!/bin/sh
# Runs the execution-spec blockchain fixtures ethrex ships a runner for on one checkout and
# keeps the raw log plus a per-fixture-file verdict list.
#
#   ef-regression.sh <ethrex checkout> <label>
#
# One test of the runner is one fixture file, which holds many cases and fails when any
# of them does. Results go to data/ef/<label>.{log,tsv}; `ef-regression-compare.py`
# reads the .tsv files.
set -u
checkout=$1
label=$2
here=$(cd "$(dirname "$0")/.." && pwd)
out="$here/data/ef"
mkdir -p "$out"
cd "$checkout/tooling/ef_tests/blockchain" || exit 1
git -C "$checkout" rev-parse HEAD > "$out/$label.commit"
# The tree actually tested, uncommitted and untracked files included.
index=$(mktemp)
cp "$(git -C "$checkout" rev-parse --git-path index)" "$index"
GIT_INDEX_FILE=$index git -C "$checkout" add -A
GIT_INDEX_FILE=$index git -C "$checkout" write-tree > "$out/$label.tree"
rm -f "$index"
cargo test --profile release-fast --no-fail-fast > "$out/$label.log" 2>&1
status=$?
grep -E '^test .* \.\.\. (ok|FAILED|ignored)' "$out/$label.log" \
  | sed -E 's/^test (.*) \.\.\. (ok|FAILED|ignored).*$/\2\t\1/' | sort -k2 > "$out/$label.tsv"
echo "exit=$status files=$(wc -l < "$out/$label.tsv") failed=$(grep -c '^FAILED' "$out/$label.tsv")"
