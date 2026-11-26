# Alternative 2, milestone 2 (`pqx-a2-m2`): implementation report

The work is finished and checked, but only the first commit exists: signing failed from the second commit on, so the rest is staged and a mechanical commit plan is in `notes/a2-m2-commits/`. Nothing was committed unsigned, nothing pushed.

## 1. Commits

| # | Hash | First line | Signed |
|---|---|---|---|
| 1 | `f0eaeef8f` | Add aggregation of leanSPHINCS signatures into one proof to ethrex-crypto. | yes (`gpgsig` header) |
| 2 | staged | Strip the leanSPHINCS proofs of a block's proof frames into one aggregate proof from LStar, … (code, unit tests, LEVM tests, 42 paths) | pending |
| 3 | staged | Lock the crates of leanVM's aggregation in the tooling workspace. (`tooling/Cargo.lock`) | pending |
| 4 | staged | Add end-to-end tests for the aggregate proof of an LStar block. (2 paths) | pending |
| 5 | staged | Document the LStar block in the EIP-8141 notes: … (`docs/eip-8141.md`) | pending |

- **State:** `HEAD` = `f0eaeef8fe0263d8302d179c1e7b9ed892480cd8`. Everything else is staged (46 paths), nothing unstaged or untracked.
- **Tree the final checks ran on:** `git write-tree` = `b3f55f6a43221613f172371acd326c683e3ffe3a`.
- **Plan:** a commit plan with one message and one path list per commit (not published). The commits are path-disjoint; no file had to be split.
- **Order differs from the brief:** the tooling lock comes after the feature commit. After `f0eaeef8f` alone, `cargo check` in `tooling` leaves the lock untouched; it changes only once `ethrex-blockchain` enables the feature.
- The module file is byte-identical to `m2/leansphincs_aggregation.rs` and already rustfmt-clean.

## 2. Tests and lint (all on tree `b3f55f6a…`)

| Command | Result |
|---|---|
| `cargo fmt --all -- --check` | exit 0 |
| `cargo clippy --release --lib --bins -F debug,sync-test -- -D warnings` | exit 0 |
| `cargo clippy --all-targets -F debug,sync-test,l2,l2-sql --workspace --exclude ethrex-prover --exclude ethrex-guest-program --release -- -D warnings` | exit 0 |
| `cargo test --release --workspace --exclude ethrex-prover` | exit 0: 2,599 passed, 0 failed, 11 ignored, 58 binaries and doc-test sets. `ethrex_tests`: 1,448 passed, 1 ignored |
| `cd tooling && cargo check --release -p ef_tests-blockchain -p ef_tests-statev2 -p ethrex-evm -p migrations -p ef_tests-engine --all-targets` | exit 0 |
| `cargo test --release -p ethrex-crypto --features leansphincs-aggregation,c-kzg --lib -- leansphincs` (commit 1) | 4 passed |

- The 11 ignored are not mine (I did not list them individually).
- The intermediate commits were not built on their own; only the final tree was.
- `cargo clippy -p ethrex-crypto` or `-p ethrex-guest-program` alone fails on `crates/common/crypto/kzg.rs:289` (`needless_return`, only without `c-kzg`). I did not touch that file.
- **New tests: 44.**
  - 19 end-to-end in `test/tests/blockchain/eip8141_aggregate_proof_tests.rs`.
  - 10 in `test/tests/levm/eip8141_stripped_proof_tests.rs`.
  - 15 unit tests in `block.rs`, `genesis.rs`, `aggregate_proof.rs`, `rpc/types/{block,payload}.rs` and the guest's `execution.rs`.
- All six requested groups are covered. Each rejection is asserted on three import paths (`add_block`, pipeline with BAL, pipeline without) and several also as `INVALID` through `engine_newPayloadV5`.
- **Existing test files touched:** one mechanical line each, no assertion changed.
  - `aggregate_proof: None` in `BlockBody` literals: `l1_tx_type_tests.rs`, `logs_bloom_tests.rs`, `typed_zero_transaction_tests.rs`, `wrong_chain_id_tests.rs`, `frame_tx_validation_tests.rs`, `ssz_round_trip.rs`, `store_tests.rs`.
  - `stripped_proofs: Default::default()` in `FrameTransaction` literals: `levm/eip8141_tests.rs`, `levm/eip8250_tests.rs`.
  - The same kind of line went into in-crate test literals and four tooling files.

## 3. Decisions and ambiguities

**Decisions beyond DESIGN.md and the pinned text**

1. **Where the stripped state lives.** `FrameTransaction::stripped_proofs` (frame index to `proof_length`), not a field of `Frame`. A `Frame` field would have added a line to about 160 existing literals, 130 of them in existing tests. The wire encoding is per frame, as DESIGN says.
2. **Decoding.** Only a proof frame may have a list for `data`; it must be exactly `[claim, proof_length]` with a 64-byte claim, or the transaction does not decode. A `proof_length` other than 7740 decodes and is rejected by the validity rule.
3. **Limit rule.** A stripped frame whose `limits.execution` is below 13,300 (13,200 plus the warm access) makes its transaction invalid at execution, as the frame with its proof would. The pinned text names this condition; DESIGN omits it and says the claim holds.
4. **Block access list.** A stripped frame still records its verifier as touched, so a block executes identically stripped or not.
5. **Where the builder strips.** After execution: the payload is built from pool transactions with proofs (each verified by its frame), then `PayloadBuildResult::with_aggregate_proof` strips, aggregates and resets `transactions_root`, `aggregate_proof_hash` and the block hash. State root, receipts, gas and BAL are untouched. Intermediate rebuilds are valid unstripped blocks with an empty proof.
6. **May, not must.** An LStar block whose eligible proofs all stay in their transactions is valid with an empty proof; only the builder strips everything.
7. **Repeated claims.** A claim shared by several stripped frames is proven once (the builder deduplicates before proving). Tested.
8. **Pool removal.** `remove_block_transactions_from_pool` finds a stripped transaction's pooled form by signature hash among the sender's pending frame transaction.
9. **Rejection points.** The pool rejects a stripped transaction at every fork (`MempoolError::FrameTxStrippedProof`), which covers gossip and `eth_sendRawTransaction`. The builder refuses one in `apply_tx_to_payload`. The VM rejects one before LStar.
10. **Engine API.** `aggregateProof` passes through like `burnedFees`, with no fork normalization. Absent from an LStar payload, or present (even `0x`) before LStar, gives `INVALID`. This differs from `pqx-a1-m2`, which reads an absent field as the empty proof. The field is also in the payload bodies.
11. **Size bound.** Checked in block validation, after `into_block` has hashed the proof, not in the Engine handler.
12. **Header rules.** Required from LStar and forbidden before in `validate_prague_header_fields`; forbidden in the Cancun and pre-Cancun variants. The native check is keyed on `is_lstar_activated`.
13. **RPC.** `size` leaves the proof out, `aggregateProof` appears in the full block body, and a stripped frame's JSON shows the claim as `data` plus `proofLength`.
14. **Guest.** Rejects a block with a stripped frame or a non-empty proof (`InvalidBlockError::AggregateProofNotVerified`). `verify_stateless_block` gives an LStar block rebuilt from the SSZ request the empty proof and its commitment, so LStar blocks without stripped frames still verify statelessly.
15. **Static rules.** `validate_stripped_proofs` is part of `validate_static_constraints`, so the VM enforces eligibility as well as the block check.
16. **Trust boundary.** The VM treats a stripped claim as proven; soundness rests on `validate_aggregate_proof` having run, which both import paths do.

**Ambiguities and contradictions in the text**

- **Encoding.** The text says the stripped frame "keeps its elided form", but a frame's `data` is a byte string and the elided form exists only inside the signature hash. The wire form is undefined.
- **Transaction hash.** The text says the signature hash and the charge do not change and is silent on the transaction hash. Proof Malleability says replacing a proof "changes the transaction hash", so stripping does too. Consequences: the hash returned at submission names nothing on chain, and a stripped transaction cannot return to the pool after a reorg because its signature is gone.
- **"The frame's limit covers its verifier's cost."** The text does not say whether the cost includes the entry access charge, nor whether this restricts the builder or is a validity rule. DESIGN contradicts it by omission.
- **Committed proofs.** The text lets them leave if the aggregate shows the digest. The backend proves only `(key, msg)`, and the elided form of a committed frame has three items. They are never stripped.
- **"How the transaction executes" is unchanged**, yet the verifier is not called. Whether the verifier still counts as touched (EIP-7928) is unstated.
- **Statement.** A claim is `(verifier, key, msg)`; the aggregate's statement is `(key, msg)`. The verifier is implicit, which holds only while one scheme is aggregated.
- **May or must.** "Let the protocol strip" does not say whether an LStar block must strip every eligible proof.
- **Repeated claims** are not addressed.
- **Gas.** Unchanged gas means the payer still pays the calldata floor for 7,740 bytes the block no longer carries (495,360 of 513,009 gas), so block capacity in these transactions does not grow.
- **Block side.** Body item, header field, Engine API, SSZ and the consensus layer are all left to the later EIP.

## 4. Milestone-1 code from LStar on

| Code | Status |
|---|---|
| `Frame`, `FrameMode::Proof`, proof flags, `proof_claim`/`proof_bytes`/`proof_key`/`proof_msg` | reused unchanged |
| `Frame` RLP decode | modified (through `DecodedFrame`; list `data` accepted for proof frames) |
| `Frame` RLP encode | reused; wrapped by `EncodedFrame` for stripped frames |
| `SigHashFrame`, `compute_sig_hash` | modified to take the stripped length; output unchanged for unstripped transactions |
| `elided_proof_len` | modified (uses the kept length) |
| `data_cost`, `calldata_tokens`, `mandatory_gas`, `max_gas`, `fee_budget` | reused unchanged |
| `validate_static_constraints` | modified (adds stripped rules) |
| `FrameTransaction` RLP encode/decode, JSON `FrameEntry` | modified |
| Verifier precompiles (secp256k1, P-256, leanSPHINCS) | reused unchanged; the leanSPHINCS one is bypassed for stripped frames on import, still called by the builder, the pool and unstripped frames |
| `VM::proof_frame_claim_holds` | modified (early return for a stripped frame after the access charge and BAL record) |
| `proof_frame_calldata`, pure context, `validate_precompile_claims` | reused unchanged |
| `execute_frame_tx` | modified (fork gate) |
| `simulate_validation_prefix` | modified mechanically (passes the flag, never set in the pool) |
| `FRAMEPARAM 0x04` | modified (`frame_data_len`) |
| `PROOFPARAM`, `TXPARAM 0x0B`, `FRAMEDATALOAD`/`COPY`, default code | reused unchanged |
| Pool admission `validate_transaction` | modified (one rejection) |
| `remove_block_transactions_from_pool` | modified |
| `create_payload`, `initiate_payload_build`, `build_payload_loop`, `build_payload`, `build_payload_with_transactions`, `apply_tx_to_payload` | modified |
| `fill_transactions`, `finalize_payload` | reused unchanged |
| Transaction gossip, `eth_sendRawTransaction` | reused unchanged |
| Made dead from LStar | nothing |
| **New:** block field | `BlockBody::aggregate_proof`, `Block::length_without_aggregate_proof` |
| **New:** header field | `BlockHeader::aggregate_proof_hash`, header rules, `validate_aggregate_proof_commitment` |
| **New:** Engine API | `aggregateProof` on `ExecutionPayload` and both payload-body types |
| **New:** storage, devp2p | no new code; the body's RLP carries the proof |
| **New:** builder | `with_aggregate_proof`, `strip_and_aggregate`, `aggregate_signatures`, `prepare_prover` |
| **New:** stripped encoding | `stripped_proofs`, `strip_proofs`, `stripped_claims`, `validate_stripped_proofs`, `EncodedFrame`/`DecodedFrame` |
| **New:** validation | `crates/blockchain/aggregate_proof.rs` (`validate_aggregate_proof`) |
| **New:** pool | `Mempool::remove_frame_transaction_by_sig_hash` |
| **New:** guest | `reject_unverified_aggregate_proof`, empty-proof injection |

## 5. Numbers printed by the tests

**Transition** (one account; code hash and storage root asserted equal at blocks 0, 1 and 2):

| | Hegota block (nonce 0) | LStar block (nonce 1, signed and pooled before the fork) |
|---|---|---|
| Gas | 513,009 | 513,009 |
| Hash in the pool | `0x7718e311e947ebf35cf5896ad99cb21135d5cfacf69bcf917c01e1da353501a3` | `0x47ef604aeda90384ff7e1f210a9c18e6814de6f77b5992d0f554ee0b9dc20367` |
| Hash in the block | same as in the pool | `0xada972c99008e6beaf50c8cce5e5fcb7aa39473c40844e39b240fdcc6f0f2cc5` |
| RLP block | 8,605 bytes | 905 bytes |
| Aggregate proof | none | 202,232 bytes |

- One transaction is 7,947 bytes with its proof and 208 bytes stripped.
- **Block of 4 transactions, 5 leanSPHINCS proofs** (3 stripped, 1 readable and 1 committed kept): LStar is 17,118 bytes of RLP block plus a 222,088-byte proof; Hegota with the same transactions is 40,294 bytes. Both use 2,551,967 gas.
- With few signatures the LStar block is larger in total: 203,137 against 8,605 bytes for one.

## 6. Diff size

Taken as `git diff --cached --shortstat f9256461a`, which is what `f9256461a..HEAD` will be once the plan runs:

- **Total:** 51 files changed, 4,798 insertions(+), 52 deletions(-).
- **`-- crates cmd`:** 30 files changed, 1,736 insertions(+), 51 deletions(-). Without the shared module: 29 files, 1,520 insertions.
- Within `crates`, roughly 1,108 added lines are production (147 of them the shared module) and 628 are in-crate tests.
- `test/`: 13 files, +2,464. `docs/`: +190 −1. Lock files: +402.

## 7. Not done, and limits

- **Commits 2 to 5** were not created (signing). The plan and tree hash above let you reproduce them.
- **No benchmarks**, as instructed; proving and verification time were not measured.
- **Consensus side untouched.** The SSZ `NewPayloadRequest` has no proof field, and an unmodified consensus client would drop `aggregateProof`, making every LStar payload `INVALID` under the strict reading in decision 10. The only LStar flow in the repo (`l1_native.json`) runs with `--dev`, which round-trips the field.
- **Proving sits inside `getPayload`**, and `get_payload` holds the payload-list mutex while the build task finishes, as before.
- **No cap on stripped frames per block.** A proof over 1 MiB fails the build.
- **Not exercised:** tracing of a stripped transaction, L2 under LStar (its sequencer never strips), EF or hive fixtures (none exist for this block).
- I sent one mid-task message to `main` about the signing failure, and wrote the commit plan outside the worktree at the coordinator's request.

Files to start from:
- `<experiment>/notes/a2-m2-commits/PLAN.md`
- `<checkouts>/ethrex-wt/pqx-a2-m2/crates/blockchain/aggregate_proof.rs`
- `<checkouts>/ethrex-wt/pqx-a2-m2/crates/common/types/transaction.rs` (`stripped_proofs`, `strip_proofs`)
- `<checkouts>/ethrex-wt/pqx-a2-m2/crates/blockchain/payload.rs` (`with_aggregate_proof`)
- `<checkouts>/ethrex-wt/pqx-a2-m2/test/tests/blockchain/eip8141_aggregate_proof_tests.rs`
- `<checkouts>/ethrex-wt/pqx-a2-m2/docs/eip-8141.md` (section "LStar: stripped proofs and the aggregate proof")
