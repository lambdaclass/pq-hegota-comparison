# Methodology

## Machines

| | Measurement host (every lifecycle table, the aggregation tables) | Second host (replica of the aggregation benchmark only) |
|---|---|---|
| CPU | AMD Ryzen 9 9950X3D, 16 cores / 32 threads, no GPU used | same model |
| Memory | 64 GB DDR5, 2 x 32 GB running at 4800 MT/s | 128 GB DDR5, 4 x 32 GB running at 3600 MT/s |
| OS | Debian 13, Linux 6.12, x86_64 | same |
| Frequency scaling | amd-pstate active, governor powersave, energy preference performance | same |

Correctness runs (the branches' test suites, lint, the execution-spec regression runs) ran on a
laptop (Apple M3 Max); nothing timed comes from it.

## Build

- ethrex: each branch's own toolchain (Rust 1.97.1 on the four alternatives, 1.93.0 on the
  baseline), the repository's release profile (opt-level 3, thin LTO, one codegen unit) and
  `RUSTFLAGS="-C target-cpu=native"`, for milestone 1 and milestone 2 alike. One build directory
  per source tree.
- Standalone prover benchmark (`aggbench/`): Rust 1.97.1, leanVM's own release profile and
  `-C target-cpu=native`.
- Each meta file in `data/life-office-4/` records the compiler, the profile, the flags and the CPU
  features compiled in for the run it describes.

## The lifecycle harness

One harness, the same bytes on every branch (`harness/lifecycle.rs`, `checks.rs`, `mod.rs`; hashes
in `COMMITS.md`), drives the client in-process through its own entry points. Only `adapter.rs`
differs per alternative and milestone. For every workload and block size, each iteration:

1. submits every transaction through the JSON-RPC dispatcher (`eth_sendRawTransaction`): decoding
   and pool admission are timed together, per transaction;
2. admits the same transactions on another fresh node the way the networking layer does when a
   peer delivers them, timed per transaction;
3. builds a block with the payload builder under the block gas limit of the run: timed
   (`create_payload` plus `build_payload`). At milestone 2 this includes making the aggregate proof;
4. imports that block on a fresh node, once per import path: `add_block` (sequential execution)
   and `add_block_pipeline` (the path `engine_newPayload` takes; execution on a thread pool):
   each timed. At milestone 2 this includes verifying the aggregate proof.

A fresh in-memory node is built for every step of every iteration. Keys and signatures are
generated outside every timed region and cached on disk; the alternatives share the cache, so they
are measured with the same keys and signatures.

Workloads, each with its own account per transaction (the pool admits one pending frame
transaction per sender and per payer):

| Name | What one transaction does |
|---|---|
| `transfer` | an account controlled by one leanSPHINCS key transfers value |
| `contract_call` | the same account calls a contract that writes one fresh storage slot |
| `two_claims` | an account controlled by two leanSPHINCS keys transfers value: two signatures |
| `eip1559_transfer`, `eip1559_contract_call` | ordinary EIP-1559 transactions with secp256k1 signatures, run on every branch as a same-compiler reference |

The baseline runs `transfer` and `contract_call` as EIP-8141 frame transactions authorized by a
secp256k1 signature through the default code.

Block sizes: 1, 16, 64, 128, 256 transactions, and `max`. For `max` the harness learns the gas of
one transaction from a block of one, offers the pool as many as the gas limit admits plus 8, and
records what the builder includes and what stopped it. The builder runs with no deadline: no
`engine_getPayload` request and no slot timer cuts it short, so construction time at `max` is the
time to drain the pool, not a time budget. A fixed size the block cannot hold is recorded as not
fitting and is not measured.

Statistics: 3 untimed warm-up iterations, then 30 timed iterations at every block size (the
campaign sets `PQX_ITERATIONS=30` and `PQX_ITERATIONS_LARGE=30`). Each timing carries count,
minimum, maximum, median, 95th percentile (nearest rank), mean, sample standard deviation and every
raw sample, in nanoseconds. Admission timings have one sample per transaction per iteration.

Threads: the main pass leaves the thread pool that executes a block's transactions at its default
(32 threads on this machine). A second pass repeats block sizes 256 and `max` with
`RAYON_NUM_THREADS=1`. That setting does not reach the prover, which has its own thread pool (all
cores in these runs); the standalone benchmark has the prover's thread sweep.

Verification micro-benchmark: 1,000 single verifications of one signature with the function the
client itself calls, and 30 batches of 256 verifications on one thread and on 32.

## How each reported quantity is obtained

| Quantity | Source |
|---|---|
| Canonical transaction size | RLP of the transaction as a user signs and submits it |
| Signature bytes beside the transaction | what travels with it but is not part of its encoding (witnesses), as the adapter reports |
| Submitted and peer forms | the bytes given to `eth_sendRawTransaction` and the bytes peers exchange |
| Block size | RLP of the block plus anything the block carries outside its RLP (none on these branches: proofs and witness lists are inside the body's encoding) |
| Gas | the block header's gas used; per transaction, that divided by the transactions included |
| Capacity under all limits | what the builder includes at `max` |
| Capacity by gas alone | the gas limit divided by the gas of one transaction |
| What stopped the builder | block gas limit, block size limit or pool size, as the harness derives them; a limit of the proposal's own is taken from the record's list of limits (`scripts/life-analyze.py`) |
| Mempool volume | the peer form's bytes times the transactions included |
| Signature verification time | the micro-benchmark |
| Transaction validation time | admission by RPC and from a peer, per transaction |
| Block construction and validation time | steps 3 and 4 above |
| Proof size, proving time, proof verification time, memory | at the block level from the lifecycle records; for the prover alone from `data/agg-office-4/` and `data/agg-office-2/` |

## The aggregation backend and its benchmark

leanVM's recursive aggregation (`lean_vm` at `92a97c9`, experimental prover), the same for the four
alternatives through one module that is byte-identical on every branch
(`m2/leansphincs_aggregation.rs`): a tree of leaves of at most 512 signatures and
nodes of at most 16 children, code rate 1/2, built sequentially (the prover allows one proof at a
time in a process). The statement a proof covers is the sorted list of `(public key, message)`
claims; a validator rebuilds the claims from the block and verifies the proof against them.

The standalone benchmark (`aggbench/`, `scripts/agg-campaign.sh`) measures the prover alone, one
process per configuration: batch sizes 1 to 4,096 with the default tree; leaf sizes 128 to 2,048
at 2,048 signatures; code rates 1/2 to 1/16 at 512; prover threads 1 to 16 at 512; and 4,096
signatures with leaves at rate 1/2 and nodes at rate 1/8. 30 measured iterations after warm-up
(10 for the thread sweep), a 2 s pause before each, 30 verifications of every proof, and a check
that the proof does not verify for a substituted claim or with a claim missing. Peak resident
memory is the process's.

## Keeping the machine quiet

Every measured step waits until no other process uses more than half a core for three checks in a
row, samples the process list every five seconds while it runs, and is discarded and repeated if a
foreign process appears (`scripts/quiet.sh`). In the campaigns whose data is in this repository no
step was discarded: `data/life-office-4/load.log` has 27 clean steps. The aggregation campaign's log
lists eight discarded runs on each host; they were false alarms of an earlier version of the
detector (it counted its own `ps`), and those configurations were run again clean.

## Lines of code

`scripts/complexity.py` attributes every added and deleted line of a diff to a category
(production, tests, documentation, tooling, generated or lock, build configuration) and, for
production and tests, to a component, by file path and, in the two files that mix responsibilities
(`transaction.rs`, `blockchain.rs`), by enclosing function. Lines inside a `#[cfg(test)]` module
count as tests. Milestone 1 is the diff from the commit that bumps the Rust toolchain (a
prerequisite of the leanSPHINCS verifier crate, common to the four) to the milestone-1
implementation. Milestone 2 is the diff from there to the branch tip, without the harness
directory, minus the lines of the commit that adds the IStar fork to the client, which is reported
apart. The consensus-client numbers are plain `git diff --shortstat` figures reported by its
implementer (`notes/consensus-client-variants.md`).

## Regression runs

`scripts/ef-regression.sh` runs ethrex's execution-spec blockchain runner (`tests@v21.0.0` plus
`tests-bogota-devnet@v2.0.0`, 18,808 fixture files, one test per file) on a tree and records the
commit and the tree. `scripts/ef-regression-compare.py` takes the verdicts from the list of
failures and the totals libtest prints after the run and groups the failing files by their first
error.

## Reproducing

The commands below are the campaigns as they were run. [`README.md`](README.md) says which commit
of which branch each label stands for, and [`COMMITS.md`](COMMITS.md) has every hash.

```sh
# 1. Copy a working tree to the measurement host and record the tree that will be measured.
scripts/push-source.sh <host> <label> <ethrex checkout>

# 2. On the host, from the experiment directory: build, run the harness's checks, measure.
#    Milestone-2 adapters activate IStar themselves, so the fork argument stays hegota.
scripts/life-campaign.sh base:hegota a1-m1:hegota a2-m1:hegota a3-m1:hegota a4-m1:hegota \
                         a1-m2:hegota a2-m2:hegota a3-m2:hegota a4-m2:hegota

# 3. Back on the workstation: summarize and build the tables.
scripts/life-analyze.py data/life-office-4
scripts/report-tables.py data/life-office-4 data/complexity report/generated

# The prover alone.
(cd aggbench && cargo build --release) && scripts/agg-campaign.sh && scripts/agg-analyze.py data/agg-office-4

# The two documents built from the data and from the two git clones.
scripts/results-docs.py . <ethrex clone> <ethlambda clone>

# Lines of code, regression runs.
scripts/complexity.py <ethrex checkout> <base> <head> --json out.json
scripts/ef-regression.sh <ethrex checkout> <label> && scripts/ef-regression-compare.py data/ef base <label>...
```

The labels map to commits as `COMMITS.md` says (milestone 1 at the milestone-1 commit of each
branch, milestone 2 at the tip).
