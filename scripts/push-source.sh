#!/bin/sh
# Copies the working tree of one ethrex checkout to the measurement host, exactly as it is on disk
# (committed or not), and records what was copied.
#
#   push-source.sh <host> <label> <checkout>
#
# The copy goes to ~/pqx-hegota/src/<label> on the host, without build output, fixtures or git
# metadata. data/runs/<label>.source.txt records the checkout's HEAD and the git tree hash of the
# whole working tree (tracked changes and untracked files included), so a later signed commit can
# be shown to hold exactly the tree that was measured (`git rev-parse <commit>^{tree}`).
set -eu
host=$1
label=$2
checkout=$3
here=$(cd "$(dirname "$0")/.." && pwd)
mkdir -p "$here/data/runs"
index=$(mktemp)
cp "$(git -C "$checkout" rev-parse --git-path index)" "$index"
GIT_INDEX_FILE=$index git -C "$checkout" add -A
tree=$(GIT_INDEX_FILE=$index git -C "$checkout" write-tree)
rm -f "$index"
{
  echo "label=$label"
  echo "checkout=$checkout"
  echo "branch=$(git -C "$checkout" rev-parse --abbrev-ref HEAD)"
  echo "head=$(git -C "$checkout" rev-parse HEAD)"
  echo "head_tree=$(git -C "$checkout" rev-parse 'HEAD^{tree}')"
  echo "measured_tree=$tree"
  echo "uncommitted_paths=$(git -C "$checkout" status --short | wc -l | tr -d ' ')"
  echo "copied=$(date -u +%FT%TZ)"
  echo "host=$host"
} > "$here/data/runs/$label.source.txt"
ssh -o BatchMode=yes "$host" "mkdir -p ~/pqx-hegota/src/$label"
rsync -a --delete \
  --exclude '/.git' --exclude '/target' --exclude '/tooling/target' \
  --exclude '/tooling/ef_tests/*/vectors*' --exclude '*.tar.gz' --exclude '.DS_Store' \
  "$checkout/" "$host:pqx-hegota/src/$label/"
rsync -a "$here/data/runs/$label.source.txt" "$host:pqx-hegota/src/$label.source.txt"
cat "$here/data/runs/$label.source.txt"
