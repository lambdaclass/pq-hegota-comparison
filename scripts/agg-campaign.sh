#!/bin/sh
# Recorded campaign of the standalone aggregation benchmark (aggbench).
#
#   agg-campaign.sh            run from the experiment directory, after `cargo build --release`
#                              in aggbench/ (and with `--no-default-features` in aggbench-stable/
#                              for the stable-prover point, optional)
#
# One process per configuration, so each line's peak memory belongs to its configuration.
# Raw lines go to data/agg/<sweep>.jsonl; data/agg/meta.txt records the machine and the build.
set -u
bin=${AGGBENCH:-./aggbench/target/release/aggbench}
out=${OUT:-data/agg}
cache=${CACHE:-data/signers}
mkdir -p "$out"
{
  date -u +"started %Y-%m-%dT%H:%M:%SZ"
  uname -a
  (lscpu 2>/dev/null || sysctl -n machdep.cpu.brand_string hw.ncpu hw.memsize) | head -30
  (free -g 2>/dev/null || true)
  (cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor 2>/dev/null || true)
  uptime
  (cd "$(dirname "$bin")/../.." 2>/dev/null && rustc -vV)   # the toolchain the benchmark crate pins
  echo "leanVM 92a97c919b2f2d6fe09853090b6b23f781ecec07, profile: lto=thin codegen-units=1, RUSTFLAGS -C target-cpu=native"
  sha256sum "$bin" 2>/dev/null || shasum -a 256 "$bin"
} >> "$out/meta.txt" 2>&1

"$bin" --n 4096 --generate-only --cache "$cache"
. "$(dirname "$0")/quiet.sh"

# One configuration: retried until it ran with no other job on the machine. Its lines reach the
# sweep's file only then, so the files hold clean runs alone; load.log tells what was discarded.
# done.log names the configurations already recorded, so a campaign that is started again resumes.
run() {
  name=$1
  shift
  key="$name threads=${LEANVM_NUM_THREADS:-default} $*"
  if grep -qxF -- "$key" "$out/done.log" 2>/dev/null; then
    return
  fi
  tmp="$out/.run.$$.jsonl"
  while :; do
    rm -f "$tmp"
    if quiet_run "$out/load.log" "$bin" --cache "$cache" --out "$tmp" "$@" 2>> "$out/$name.err"; then
      cat "$tmp" >> "$out/$name.jsonl"
      rm -f "$tmp"
      echo "$key" >> "$out/done.log"
      return
    fi
  done
}

# 1. Batch size, default tree: leaves of 512 signatures, fan-in 16, rate 1/2.
for n in 1 2 4 8 16 32 64 128 256 512 1024 2048 4096; do
  run batch --n "$n" --iterations 30 --warmup 2
done
# 2. Leaf size at 2,048 signatures (512 is in the batch sweep).
for leaf in 128 256 1024 2048; do
  run leaf --n 2048 --leaf "$leaf" --iterations 30 --warmup 1
done
# 3. Code rate at 512 signatures (rate 1/2 is in the batch sweep): smaller proofs, slower proving.
for rate in 2 3 4; do
  run rate --n 512 --leaf-rate "$rate" --node-rate "$rate" --iterations 30 --warmup 1
done
# 4. Prover threads at 512 signatures (the default thread count is in the batch sweep).
for threads in 1 2 4 8 16; do
  LEANVM_NUM_THREADS=$threads run threads --n 512 --iterations 10 --warmup 1
done
# 5. A leaf rate that differs from the nodes' at 4,096 signatures: large leaves proven fast, a small root.
run mixed --n 4096 --leaf-rate 1 --node-rate 3 --iterations 30 --warmup 1
date -u +"finished %Y-%m-%dT%H:%M:%SZ" >> "$out/meta.txt"
