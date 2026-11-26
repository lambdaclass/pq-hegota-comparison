# Declarative claims, LStar block (`pqx-a4-m2`): implementation report

The LStar block is implemented and tested in the worktree, but **nothing was committed when this report was written**: commit signing was unavailable during the session. All checks below ran on the final working tree and pass. The commits were created afterwards; `COMMITS.md` has the final ones.

## 1. Commits

None. State of `<checkouts>/ethrex-wt/pqx-a4-m2` (branch `pqx-a4-m2`, HEAD still `7f62ba54d`): 20 modified files and 3 new ones, all unstaged, nothing pushed.

A commit plan was written (not published): four path-disjoint commits whose paths cover exactly the 23 changed paths.

| # | Message file | Paths |
|---|---|---|
| 1 | `1-aggregation-module.txt` | `Cargo.toml`, `Cargo.lock`, `crates/common/crypto/{Cargo.toml,lib.rs,leansphincs_aggregation.rs}` |
| 2 | `2-tooling-lock.txt` | `tooling/Cargo.lock` |
| 3 | `3-lstar-aggregated-claim-witnesses.txt` | 10 files under `crates/`, 5 under `test/`, `tooling/ef_tests/engine/src/exception_mapper.rs` |
| 4 | `4-docs.txt` | `docs/eip-8141-declarative-claims.md` |

- `apply-aggregation-module.py` found its anchors; the module is byte-identical to `m2/leansphincs_aggregation.rs` (`cmp`), also after `cargo fmt`.
- Commit 3 is one commit because builder and validation must switch form together.
- The size-cap patch still applies on top: `git apply --check` passes, offsets only. I touched none of its lines. Three files are shared with it, in other regions: `transaction.rs`, the doc, and `eip8141_claims_tests.rs` (visibility only).

## 2. Tests and lint

| Command | Result |
|---|---|
| `cargo fmt --all -- --check` | pass |
| `cargo clippy --release --lib --bins -F debug,sync-test -- -D warnings` | exit 0 |
| `cargo clippy --all-targets -F debug,sync-test,l2,l2-sql --workspace --exclude ethrex-prover --exclude ethrex-guest-program --release -- -D warnings` | exit 0 (only cargo's future-incompat note for `proc-macro-error2`) |
| `cargo test --release --workspace --exclude ethrex-prover` | exit 0: 2,625 passed, 0 failed, 11 ignored over 58 result lines; `ethrex_tests` 1,464 passed, 1 ignored |
| `cd tooling && cargo check --release -p leansphincs_sender -p ef_tests-blockchain -p ef_tests-engine` | exit 0 |
| `cargo test --release -p ethrex-crypto --features leansphincs-aggregation,c-kzg --lib -- leansphincs` | 4 passed |

- The 11 ignored are one manual latency test and ten doc-tests marked `ignore`; none are mine.
- **New tests: 28.** 19 end-to-end in `test/tests/blockchain/eip8141_aggregation_tests.rs`, 3 in `test/tests/levm/eip8141_aggregation_tests.rs`, 5 unit tests in `transaction.rs`, 1 in `payload.rs`.
- All six requested groups are covered. Each rejection is asserted on both import paths (`add_block`, `add_block_pipeline`) and as `INVALID` through `engine_newPayloadV5`.
- The mixed block of test 1 also imports through `add_block_pipeline_with_witness` and `validate_blocks_statelessly`.
- One existing test file was touched: in `eip8141_claims_tests.rs`, 15 helpers and constants became `pub(crate)` so the new file reuses them (rustfmt re-wrapped one signature). No test changed.

Milestone-1 tests whose premise is the rule that changes, all kept unchanged and passing:

| Milestone-1 test | Why it still holds | Mirror test |
|---|---|---|
| `malformed_claim_witnesses_do_not_decode` (version `0x01` is unknown) | `decode_claim_witnesses` keeps the pre-LStar rules; the fork-aware decoder is new | `claim_witnesses_decode_only_under_the_version_of_their_fork` |
| "an unknown version" case of `a_frame_transaction_with_a_claim_goes_from_the_pool_into_a_block_that_imports` | `0x01` is invalid in a Hegota block | `claim_witnesses_are_valid_only_under_the_version_byte_of_the_blocks_fork` |
| `the_builder_keeps_the_claim_witnesses_within_the_block_limit` (4 of 5 fit) | Hegota accounting unchanged | the capacity test (5 of 5 at LStar) |

DESIGN.md expected a milestone-1 test that schedules only `lstar_time`; this branch has none with claims.

## 3. Decisions beyond DESIGN.md and the pinned text

They are also in the doc as decisions 43 to 57.

1. **Encoding details.** Proof first, then the list. `0x01 || rlp(["", []])`, any other item count and trailing bytes are invalid; a block without dependencies is only `b""`.
2. **Proof bound.** DESIGN's shared 1 MiB bound is `MAX_AGGREGATE_PROOF_BYTES`, checked in the decoder after `MAX_BLOCK_WITNESS_BYTES` and reported as `InvalidClaimWitnesses`.
3. **One decoder.** `decode_claim_witnesses_at(fork, bytes)` is the only reader of the version byte. `UnknownVersion` also covers the other fork's byte; I reworded its message.
4. **Check order from LStar.** Length and form, commitment, malformed claim, raw-witness count, proof present without leanSPHINCS dependencies, claim gas, raw witnesses, then the proof.
5. **New errors.** `InvalidAggregateProof(n)` and `UnexpectedAggregateProof(len)`. An empty proof with leanSPHINCS dependencies is `InvalidAggregateProof`, not a separate error.
6. **Error indices.** `ClaimWitnessesCountMismatch` counts only dependencies that take a raw witness. `ClaimNotSatisfied(index)` keeps the index in `block_dependencies`.
7. **Builder reservation: 1 MiB**, from the first leanSPHINCS dependency, toward both `MAX_BLOCK_WITNESS_BYTES` and the EIP-7934 size estimate.
   - Why: it is the only length the validity rules guarantee, so any proof the prover returns fits the block built around it.
   - Cost: it over-counts by about 650,000 bytes against the 400,000-byte backend bound, leaving about 1 MiB for raw witnesses in a block with leanSPHINCS claims (2 MiB in one without).
   - A proof over the bound, or a final string over 2 MiB, fails the build.
8. **The proof counts toward EIP-7934**, because `claim_witnesses` is in the body. This differs from Alternative 1, where the proof is outside the body.
9. **`finalize_payload` makes the proof.** Only the rebuilds inside `build_payload_loop` are sealed without it (private `finalize_payload_without_aggregate_proof`); the loop proves once at its end on a blocking thread.
   - I changed this late: the native-rollup block producer calls `finalize_payload` and stores the block directly, so it would otherwise have stored LStar blocks with an empty proof.
   - `build_payload` and `build_payload_with_transactions` prove immediately.
10. **Warm-up.** `initiate_payload_build` calls the prover setup on a blocking thread when the payload's fork is LStar or later.
11. **One feature for both verifiers.** The `leansphincs` feature of `ethrex-levm` now also enables `ethrex-crypto/leansphincs-aggregation`. `LEANSPHINCS_VERIFIER_LINKED` answers for both, and the guest code is untouched.
12. **Pool pre-check unchanged.** "Own witnesses fit a block" still measures the raw form; it cannot bind at either fork (at most 64 × 7,740 bytes).
13. **Claim-gas bound unchanged.** It still sums leanSPHINCS claims, though no per-claim verifier runs for them at LStar.
14. **Metrics.** Same names; the witness count is of raw witnesses, the bytes include the proof. Proving time and proof size go to a `debug!` line.
15. **Exception mapper.** The two new error texts are added to the `INVALID_CLAIM_WITNESSES` regex.
16. **Doc comments** on `BlockBody::claim_witnesses` and the RPC `FullBlockBody` field now mention the LStar form.

**Ambiguities and gaps in the text** (what it states, what it leaves open, what I chose):

- **Fate of version `0x00`.** The text says an upgrade "can introduce a new version byte" and nothing about the old one. If both stayed valid, a builder could skip aggregation and validators would keep both paths. I chose one byte per fork. Consequence: a small block cannot opt out, and with one signature its `claim_witnesses` is 26 times longer than the raw form.
- **What the proof commits to.** The text says a dependency maps onto EIP-8288's triple and describes the upgrade as a version byte only. EIP-8288 adds a header digest of the dependencies as the proof's public input ("TBD" function). With no such field, only a node holding the transactions can tell which claims a proof covers. I rebuild the `(key, msg)` list from the block. `gas_limit` and `witness_len` are outside the statement.
- **The discount.** Witness bytes "can later be discounted when replaced by an aggregate proof", with no rule. A leanSPHINCS claim therefore pays 30,960 gas for 7,740 bytes the block does not carry, and nothing prices the proof.
- **`MAX_BLOCK_WITNESS_BYTES` and a proof.** The text does not say whether a proof counts toward it, has its own bound, or counts toward EIP-7934. I applied all three.
- **Builder before the proof exists.** Rule 1 must hold for a byte string whose length is unknown until proving. The text does not mention it; hence the reservation.
- **Order of raw witnesses.** Rule 3 pairs `witness_j` with `block_dependencies[j]`. With leanSPHINCS entries removed I kept the order of the remaining entries.
- **Dependencies but none aggregatable.** The text does not say whether such a block may stay in version `0x00`. I chose `0x01` with an empty proof.
- **Who aggregates and when.** Unstated. With the builder alone, proving sits inside `getPayload`. EIP-8288 also aggregates in the mempool; this text's pooled form has one raw witness per claim and only wrapper version 0.
- **Pruning.** One hash commits to proof and raw witnesses together, so they can only be pruned together.

I found no contradiction between DESIGN.md and the pinned text. Its claim that the upgrade needs no change to `tx_body`, `tx_hash`, `HASCLAIM` or deployed accounts held in the implementation.

## 4. Milestone-1 code from LStar on

| Code | Status from LStar |
|---|---|
| `Claim`, `Dependency`, `block_dependencies`, both hashes, static constraints, all gas functions | reused unchanged |
| `HASCLAIM`, default code, pure context, `verify_dependency` for raw witnesses | reused unchanged |
| Header field and its validation, genesis, `compute_claim_witnesses_hash`, `validate_block_body` | reused unchanged |
| Engine API types and handlers, block JSON, storage, `BlockBodies`, `PooledTransactions` | reused unchanged |
| `PooledFrameTransaction`, mempool, admission, `new_claim_witnesses`, the builder's custom-claim re-check | reused unchanged |
| Guest `verify_claim_witnesses`, `LEANSPHINCS_VERIFIER_LINKED`, sender tool | reused unchanged |
| `verify_claim_witnesses` (`crates/vm/claims.rs`) | modified: fork-aware decode, split of dependencies, proof check |
| `decode_claim_witnesses`, `ClaimWitnessesDecodeError` | modified: delegates with Hegota rules; two new variants, one message reworded |
| `validate_claim_witnesses` (blockchain) | modified: metrics only |
| `PayloadBuildContext`, `PayloadBuildResult`, `fill_transactions`, `apply_transaction`, `finalize_payload`, `build_payload*`, `build_payload_loop`, `initiate_payload_build` | modified |
| `InvalidBlockError`, levm `leansphincs` feature, blockchain `Cargo.toml`, exception mapper | modified |
| `encode_claim_witnesses`, `claim_witnesses_len_for_payload`, `CLAIM_WITNESSES_VERSION_RAW`, `EmptyList` | bypassed (still used before LStar) |
| `leansphincs_verifier` in block import | bypassed (the pool still uses it) |
| `leansphincs_aggregation.rs`; `ClaimWitnesses`, `Dependency::is_aggregated`, the aggregated encode/length/decode functions and two constants | new |
| `verify_aggregated_dependencies` (levm); `aggregate_claim_witnesses`, `prepare_claim_aggregation`; `put_aggregate_proof`, `with_aggregate_proof`, `claim_witnesses_len_with` | new |

Nothing became dead code. **The header, the Engine API, storage, devp2p and the pooled form needed no change**: no field, method, table, message or protocol version was added or altered.

## 5. Numbers printed by the tests

Transition test (one chain, Hegota at genesis, LStar from block 2; code hash and storage root asserted equal at blocks 0, 1, 2):

| | Hegota block (nonce 0) | LStar block (nonce 1, signed and pooled before the fork) |
|---|---|---|
| Gas paid | 60,878 | 60,878 |
| RLP block | 8,605 bytes | 203,493 bytes |
| `claim_witnesses` | 7,747 bytes | 202,626 bytes (proof 202,616) |

- The second transaction's hash is `0x06d1769ee70523cbb1076eaddeefd7351c50a5aa5b529abe84f5f58d8dad82de` in the pool and in the block (asserted).
- The pool's witness before the build is the pre-fork signature, and the block's proof verifies for it.

Mixed block (5 transactions: 3 leanSPHINCS with one shared explicit-message dependency, 1 secp256k1, 1 custom; 6 dependencies, 4 of them leanSPHINCS):

| | Hegota | LStar |
|---|---|---|
| RLP block | 32,764 bytes | 233,945 bytes |
| `claim_witnesses` | 31,076 bytes | 232,247 bytes (proof 232,136) |
| Gas used | 323,770 | 323,770 |

- **Gas unit test:** a leanSPHINCS claim adds 44,764 gas at both forks.
- **Capacity:** `MAX_BLOCK_WITNESS_BYTES // 7740 = 270`. Five transactions of 64 claims each (320 dependencies) all enter one LStar block; the milestone-1 test shows only four fit at Hegota.
- That block's `claim_witnesses` is 324,066 bytes against 2,476,800 bytes of raw witnesses, and it imports on both paths.
- No production constant was changed for the capacity test. All 22 new tests in the binary run in about 9 seconds.

## 6. Diff size

Against `7f62ba54d`, working tree, including the three untracked new files (computed with a temporary index):

- Total: `23 files changed, 3946 insertions(+), 105 deletions(-)`
- `-- crates cmd`: `13 files changed, 1103 insertions(+), 82 deletions(-)`

Of the total, 402 lines are the two lock files and 2,184 the two new test files. Of `crates`, 216 lines are the shared module.

## 7. Not done, and limits

- **Commits and signatures**, for the reason above.
- **Proving time** is not measured (no benchmarks, as instructed).
- **Custom verifier pre-state at LStar** has no new end-to-end test (verifier deployed in the same block); the code path is the milestone-1 one. The LStar tests cover a rejected custom witness and the claim-gas bound.
- **Raw-witness room beside the reserved proof** is pinned only by the `payload.rs` unit test. An end-to-end case needs over 1 MiB of custom witnesses, which the block gas limit does not allow in a test.
- **Importing nodes do not warm the verifier.** leanVM builds its program lazily on the first verification; only the builder calls the setup.
- **Proving is inside the `getPayload` wait**, as on `pqx-a1-m2`. Outside the loop, `finalize_payload` proves on the caller's thread, including the native-rollup producer's async task.
- **L2 sequencer builders** are untouched. The standard one never gathers claim witnesses, as in milestone 1.
- **Consensus client**: nothing changed and nothing is needed, since field, bound and Engine API key are the same.
- Outside the worktree I wrote only the commit plan directory and logs under `/tmp`.
