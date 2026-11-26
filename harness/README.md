# Measurement harness

One harness drives the same transaction lifecycle on every branch under comparison, in-process,
through the client's own entry points:

1. submission of every transaction through the JSON-RPC dispatcher (`eth_sendRawTransaction`),
2. admission to the pool,
3. construction of a block by the payload builder under the block gas limit of the run,
4. import of that block on a fresh node, once per import path (`add_block` and
   `add_block_pipeline` with the block's access list, the path `engine_newPayload` takes),
5. admission of the same transactions on another fresh node as a peer delivers them.

A fresh in-memory node is built for every step of every iteration. Keys and signatures are generated
outside every timed region and cached on disk.

## Files

| File here | In each worktree | Same on every branch |
|---|---|---|
| `lifecycle.rs` | `test/tests/pqx/lifecycle.rs` | yes (compare the hashes below) |
| `checks.rs` | `test/tests/pqx/checks.rs` | yes |
| `mod.rs` | `test/tests/pqx/mod.rs` | yes |
| `adapter-a1.rs` | `test/tests/pqx/adapter.rs` on `eip-8504-proof-frames` at its milestone-1 commit | no: Alternative 1, EIP-8504, Hegotá block |
| `adapter-a1-m2.rs` | the same file at the tip of `eip-8504-proof-frames` | no: Alternative 1, IStar block |
| `adapter-a2.rs` | the same file on `eip-8141-proof-frames` at its milestone-1 commit | no: Alternative 2, the PROOF frame proposal, Hegotá block |
| `adapter-a2-m2.rs` | the same file at the tip of `eip-8141-proof-frames` | no: Alternative 2, IStar block |
| `adapter-a3.rs` | the same file on `eip-8141-leansphincs-signature-list` at its milestone-1 commit | no: Alternative 3, the signature-list proposal, Hegotá block |
| `adapter-a3-m2.rs` | the same file at the tip of `eip-8141-leansphincs-signature-list` | no: Alternative 3, IStar block |
| `adapter-a4.rs` | the same file on `eip-8141-segregated-claims` at its milestone-1 commit | no: Alternative 4, declarative claims, Hegotá block |
| `adapter-a4-m2.rs` | the same file at the tip of `eip-8141-segregated-claims` | no: Alternative 4, IStar block |
| `adapter-base.rs` | the same file on `pqx-base` | no: the unmodified chain |

Each worktree also has the line `mod pqx;` in `test/tests/tests.rs`. Nothing else is changed.

`lifecycle.rs` is the harness and the two measurements. `checks.rs` holds the tests that run with
the ordinary test suite: the lifecycle on two transactions per workload, the migration of an
existing account, and ten negative tests. `adapter.rs` is the only file a new alternative or a new
milestone writes; its interface is documented at the top of `lifecycle.rs`.

Revision of these copies:

| File | SHA-256 |
|---|---|
| `lifecycle.rs` | `6c0b7a463ee1220247a30ecb1f1c0e4001cfbf13c560a90327281af528cac025` |
| `checks.rs` | `48d4e610594f7cbe34a904035a38f0bef6c52811b2a1803fa594372692964d5f` |
| `mod.rs` | `91384933af5eb638a47a5ff29c81f33dbe903129b379059952d3ab3a7fc48b28` |

| Worktree | Branch | Commit that adds the harness |
|---|---|---|
| `pqx-a1` | `pqx-a1` | `fb734237e` |
| `eip-8141-proof-frames` | `eip-8141-proof-frames` | `9d4d82938` |
| `eip-8141-leansphincs-signature-list` | `eip-8141-leansphincs-signature-list` | `bce019c45` |
| `pqx-base` | `pqx-base` | `e460c708d` |

Check that the generic files are identical:

```sh
cd ~/Repositories/lambdaclass/ethrex-wt
shasum -a 256 {eip-8504-proof-frames,eip-8141-proof-frames,eip-8141-leansphincs-signature-list,eip-8141-segregated-claims,pqx-base}/test/tests/pqx/{lifecycle,checks,mod}.rs
```

## Branches and milestones

Each alternative is one branch that holds both milestones: the Hegotá block (milestone 1) and, on
top of it, the IStar block with one aggregate proof (milestone 2). The harness's generic files are
the same at every commit that has them; `adapter.rs` is the Hegotá adapter up to the milestone-1
commit and the IStar adapter at the tip. Milestone 1 is measured at the milestone-1 commit and
milestone 2 at the tip:

| Alternative | Branch | Milestone-1 commit | Tip |
|---|---|---|---|
| 1 | `eip-8504-proof-frames` | `1b8a96a44` | `4bf8a36b8` |
| 2 | `eip-8141-proof-frames` | `af1dc7586` | `a696cc0dc` |
| 3 | `eip-8141-leansphincs-signature-list` | `ba032e307` | `344010967` |
| 4 | `eip-8141-segregated-claims` | `4e36b45f5` | `95da93b97` |

An IStar adapter activates IStar at the genesis block itself, so its runs do not set `PQX_FORK`;
each record's `fork` field says `IStar` (the meta file's `settings.fork` echoes `PQX_FORK` and says
`hegota`). The campaign script is `scripts/life-campaign.sh`; `scripts/push-source.sh` copies a
working tree to the measurement host and records the git tree that was measured.

## Running a campaign

Per worktree, on an idle machine, one worktree at a time:

```sh
cd ~/Repositories/lambdaclass/ethrex-wt/<worktree>
export PQX_OUT=<directory for the results>
export PQX_KEY_CACHE=<directory for the key and signature cache>   # share it between worktrees

# Build first, so that no compilation runs beside a measurement.
cargo test --release -p ethrex-test --test ethrex_tests --no-run

# The lifecycle: every workload at 1, 16, 64, 128, 256 transactions and the most that fits.
cargo test --release -p ethrex-test --test ethrex_tests -- \
  --ignored --nocapture --test-threads=1 pqx::lifecycle::measure

# The same with the pipeline's execution pool on one thread (see "Threads").
RAYON_NUM_THREADS=1 cargo test --release -p ethrex-test --test ethrex_tests -- \
  --ignored --nocapture --test-threads=1 pqx::lifecycle::measure

# One signature verification, and batches of them on one thread and on all.
cargo test --release -p ethrex-test --test ethrex_tests -- \
  --ignored --nocapture --test-threads=1 pqx::lifecycle::verification_microbenchmark
```

`pqx::` in place of the test name runs both measurements one after the other.

One configuration in isolation:

```sh
PQX_WORKLOAD=transfer PQX_N=64 cargo test --release -p ethrex-test --test ethrex_tests -- \
  --ignored --nocapture --test-threads=1 pqx::lifecycle::measure
```

The checks, which need neither `PQX_OUT` nor a cache (a cache makes them faster):

```sh
cargo test --release -p ethrex-test --test ethrex_tests -- --nocapture pqx::checks
```

### Environment

| Variable | Default | Meaning |
|---|---|---|
| `PQX_OUT` | required by the measurements | output directory |
| `PQX_KEY_CACHE` | none | key and signature cache; without it they are regenerated on every run |
| `PQX_WORKLOAD` | all | comma separated: `transfer`, `contract_call`, `two_claims`, `eip1559_transfer`, `eip1559_contract_call` |
| `PQX_N` | `1,16,64,128,256,max` | block sizes; `max` offers more than fit and records what the builder includes |
| `PQX_ITERATIONS` | 30 | timed iterations for blocks of up to 128 transactions |
| `PQX_ITERATIONS_LARGE` | 10 | timed iterations for larger blocks |
| `PQX_WARMUP` | 3 | untimed iterations before the timed ones |
| `PQX_GAS_LIMIT` | 200000000 | block gas limit of the genesis and ceiling given to the builder |
| `PQX_FORK` | `hegota` | `lstar` also activates the following fork at genesis |
| `PQX_GENESIS` | `fixtures/genesis/l1-hegota.json` | genesis file |
| `PQX_CAPACITY_MARGIN` | 8 | transactions offered beyond what the gas limit admits, for `max` |
| `PQX_PREPARE_THREADS` | available parallelism | threads that generate keys and sign, outside timed regions |
| `PQX_VERIFY_SAMPLES` | 1000 | single verifications timed by the micro-benchmark |
| `PQX_VERIFY_BATCH` | 256 | signatures per batch |
| `PQX_VERIFY_DISTINCT` | 16 | distinct signatures the batch cycles through |
| `PQX_VERIFY_BATCH_ITERATIONS` | 30 | timed batches per thread count |
| `PQX_VERIFY_THREADS` | available parallelism | threads of the parallel batch |
| `RAYON_NUM_THREADS` | available parallelism | read by the client: threads that execute a block's transactions in `add_block_pipeline` |

Nothing is read from an absolute path; every path comes from the environment or is relative to the
worktree.

### Threads

`add_block` executes a block on the calling thread on every branch. `add_block_pipeline` executes
the block's transactions on the global thread pool, sized by `RAYON_NUM_THREADS`, and computes the
state root on a fixed pool of 17 threads that the harness builds once per run. The harness cannot
query the global pool, so it records `RAYON_NUM_THREADS` and the available parallelism and derives
the pool's size from them by the library's rule. Where each alternative verifies its signatures,
and therefore whether `RAYON_NUM_THREADS` affects it, is recorded per stage in the `verification`
field of the `meta` file; it comes from the adapter's `VERIFICATION` constant.

## Output

In `PQX_OUT`, with `<id>` one of `a1`, `a2`, `a3`, `base` and `<m>` the milestone (0 for the
baseline):

- `<id>-m<m>.results.jsonl`: one JSON object per workload and block size, appended.
- `<id>-m<m>.microbench.jsonl`: the verification micro-benchmark, appended.
- `<id>-m<m>.meta.<run_id>.json`: one per invocation: machine (CPU, cores, memory, OS), `rustc -vV`,
  build profile and flags, branch, commit and number of uncommitted changes, SHA-256 of the three
  harness files, version and source revision of the verifier crate from `Cargo.lock`, thread
  settings, where signatures are verified, and the settings of the run.

Every record carries the `run_id` of its invocation. All durations are nanoseconds. Each timing has
`count`, `min`, `max`, `median`, `p95` (nearest rank), `mean`, `sd` (sample standard deviation) and
every raw sample.

Fields of a result record:

| Field | Content |
|---|---|
| `alternative`, `alternative_id`, `proposal`, `milestone`, `signature_scheme` | from the adapter |
| `workload`, `authorization`, `n`, `offered`, `included` | what was run; `n` is a number or `max` |
| `fork`, `genesis`, `chain_id` | the chain |
| `iterations`, `warmup_iterations`, `minimum_iterations`, `meets_minimum_iterations` | counts; a smoke run says `false` in the last one |
| `sizes` | canonical transaction, witness beside it, RPC and peer forms, announcement, full block RLP, header, body, bytes that travel with the block outside its RLP, the block as exchanged (the sum), the empty block, block bytes per transaction, witnesses and aggregate proof in the block |
| `gas` | block gas used, per transaction, receipts, per-frame gas of the first transaction, and its gas profile |
| `gas.first_transaction_profile` | number of signatures, signature bytes in and beside the transaction, and the components of the charge as the branch's transaction type computes them: mandatory gas, data at the standard price, data at the floor price, declared execution and state limits, and the gas the transaction reserves |
| `limits` | every limit that applies, with its value, source, layer, whether the implementation enforces it, what one transaction consumes and the bound that follows |
| `capacity` | gas of one transaction, transactions the gas limit admits, and for `max` what the builder included when offered more, with `stopped_by` (`block gas limit`, `block size limit` or `pool size`), the gas and bytes left in the block and what one more transaction needed |
| `timings_ns.admission_rpc_per_transaction` | one sample per transaction per iteration: the RPC dispatcher call, decoding and pool admission |
| `timings_ns.admission_peer_per_transaction` | the same for the peer form, through the entry point the networking layer uses |
| `timings_ns.block_construction` | `create_payload` and `build_payload` |
| `timings_ns.block_import.add_block`, `.add_block_pipeline` | import on a fresh node |
| `threads`, `memory` | thread settings and resident memory of the process when the record was written |

Every number is what the branch charges and admits under its own proposal's constants. The harness
computes no other gas schedule.

## How capacity is measured

For `PQX_N=max` the harness first builds a block of one transaction to learn the block gas one
transaction uses, offers the pool that many transactions as fit in the gas limit plus
`PQX_CAPACITY_MARGIN`, and records what the builder includes. The harness calls the builder directly
and lets it run until nothing left in the pool fits: no `engine_getPayload` request and no slot
deadline cuts the build short, so `timings_ns.block_construction` is the time to drain the pool, not
a time budget. The pool admits one pending frame transaction per sender and per payer, so every
transaction has its own funded account; the genesis of a run holds as many accounts as transactions
are offered.

## Adding an alternative or a milestone

Copy `lifecycle.rs`, `checks.rs` and `mod.rs` unchanged into `test/tests/pqx/` of the branch, add
`mod pqx;` to `test/tests/tests.rs`, and write `adapter.rs`. The interface is documented at the top
of `lifecycle.rs`; the four adapters here are worked examples (one with the signature beside the
transaction, one with it inside, one declared in the signature list, one for secp256k1). What the
harness assumes about a branch is listed under "What the harness assumes about a branch" in the same
place. For a milestone that activates at a later fork run with `PQX_FORK=lstar`, or schedule the
fork in the adapter's `prepare_genesis`.

## What the harness does not do

- It does not start network connections: the peer form is decoded and admitted through the
  networking layer's pool entry point, without the announcement and request round trip.
- It does not run a consensus client. The block is what the execution client builds and imports.
- Sizes are uncompressed RLP. devp2p compresses messages; signatures do not compress.
