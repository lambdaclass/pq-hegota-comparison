#!/bin/sh
# Recorded campaign of the lifecycle harness, on the measurement host.
#
#   life-campaign.sh <label>:<fork> [<label>:<fork> ...]      (run from ~/pqx-hegota)
#
# For each label, in order: builds the test binary of ~/pqx-hegota/src/<label> (one build at a
# time, never beside a measurement), runs the harness's own checks, then the measurements. Every
# measured step waits for a quiet machine and is repeated if another job ran beside it
# (scripts/quiet.sh). Steps already recorded in data/life/done.log are skipped, so the campaign
# can be started again. Each label builds in its own directory (target/<label>). All labels share
# one output directory and one key cache; a step's records
# reach the shared files only when the step ran clean.
#
# Settings are the harness's defaults except the ones exported below. Every build uses the
# repository's release profile and the host's instruction set.
set -u
root=$(cd "$(dirname "$0")/.." && pwd)
. "$root/scripts/quiet.sh"
out=$root/data/life
keys=$root/data/keys
logs=$root/logs
mkdir -p "$out" "$keys" "$logs"
[ -f "$HOME/.cargo/env" ] && . "$HOME/.cargo/env"
export RUSTFLAGS="-C target-cpu=native"
export PQX_KEY_CACHE=$keys
export PQX_GAS_LIMIT=${PQX_GAS_LIMIT:-200000000}
export PQX_ITERATIONS=${PQX_ITERATIONS:-30}
export PQX_ITERATIONS_LARGE=${PQX_ITERATIONS_LARGE:-30}
export PQX_WARMUP=${PQX_WARMUP:-3}
PQX_OWN='aggbench|pqx|cargo|rustc|ethrex_tests'
run_test="cargo test --release -p ethrex-test --test ethrex_tests --"

# step <label> <name> <command...>: one measured step, into a private directory first.
step() {
  label=$1
  name=$2
  shift 2
  key="$label $name"
  if grep -qxF -- "$key" "$out/done.log" 2>/dev/null; then
    return 0
  fi
  while :; do
    tmp=$out/.step.$$
    rm -rf "$tmp"
    mkdir -p "$tmp"
    export PQX_OUT=$tmp
    if quiet_run "$out/load.log" "$@" > "$logs/$label.$name.log" 2>&1; then
      for file in "$tmp"/*; do
        [ -e "$file" ] || continue
        case "$file" in
          *.jsonl) cat "$file" >> "$out/$(basename "$file")" ;;
          *) mv "$file" "$out/" ;;
        esac
      done
      rm -rf "$tmp"
      echo "$key" >> "$out/done.log"
      return 0
    fi
    # A failing command is not a noisy machine: do not loop on it.
    if tail -1 "$out/load.log" | grep -q "exit=[1-9]"; then
      echo "$(date -u +%FT%TZ) FAILED $key (see $logs/$label.$name.log)" >> "$out/load.log"
      rm -rf "$tmp"
      return 1
    fi
  done
}

for item in "$@"; do
  label=${item%%:*}
  fork=${item##*:}
  src=$root/src/$label
  cd "$src" || { echo "no source for $label"; continue; }
  export PQX_FORK=$fork
  # One build directory per source tree: cargo names a workspace's crates the same in every
  # checkout of it, so trees that share a build directory can link each other's crates.
  export CARGO_TARGET_DIR=$root/target/$label
  {
    date -u +"$label build started %FT%TZ"
    cargo test --release -p ethrex-test --test ethrex_tests --no-run 2>&1 | tail -3
    date -u +"$label build finished %FT%TZ"
  } >> "$logs/$label.build.log" 2>&1
  if ! $run_test --nocapture pqx::checks > "$logs/$label.checks.log" 2>&1; then
    echo "$(date -u +%FT%TZ) CHECKS FAILED $label (see $logs/$label.checks.log)" >> "$out/load.log"
    continue
  fi
  step "$label" measure $run_test --ignored --nocapture --test-threads=1 pqx::lifecycle::measure || continue
  # The same with the pool that executes a block's transactions on one thread, at the sizes where
  # the thread count matters.
  export RAYON_NUM_THREADS=1
  export PQX_N=${PQX_N_ONE_THREAD:-256,max}
  step "$label" measure-1-thread $run_test --ignored --nocapture --test-threads=1 pqx::lifecycle::measure
  status=$?
  unset RAYON_NUM_THREADS PQX_N
  [ "$status" -eq 0 ] || continue
  step "$label" microbench $run_test --ignored --nocapture --test-threads=1 pqx::lifecycle::verification_microbenchmark
done
date -u +"campaign finished %FT%TZ" >> "$out/load.log"
