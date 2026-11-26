# Alternative 1, milestone 2: implementation report (2026-11-26)

Milestone 2 for Alternative 1 is implemented on `pqx-a1-m2`, committed and signed. The full test suite and both clippy configurations pass on the final tree; the worktree is clean and nothing was pushed.

## 1. Commits (on top of `897a4fc9e`, all five carry an SSH signature)

| Hash | First line |
|---|---|
| `a5173c12b` | Add aggregation of leanSPHINCS signatures into one proof to ethrex-crypto. (the five shared files, as given) |
| `b4b1a8103` | Format the leanSPHINCS aggregation module with rustfmt. (the reformatted copy you sent; `cmp` against `m2/leansphincs_aggregation.rs` is identical) |
| `630cc5b52` | Lock the crates of leanVM's aggregation in the tooling workspace. (`tooling/Cargo.lock`, +201 lines) |
| `bee5a4f3f` | Carry EIP-8288's dependency proof in the block from LStar, in place of the witnesses of EIP-8504. (code and tests, 44 files) |
| `460f4b2dd` | Document the LStar block in the EIP-8504 notes. (`docs/eip-8504.md`) |

`git log --format=%G?` prints `N` because no `allowedSignersFile` is configured locally; each commit has a `gpgsig` header.

The feature is one commit. Splitting gas from the block change would leave a commit where an LStar block charges proof gas while still carrying witnesses, or the reverse.

## 2. Tests and lint (final tree = `HEAD`)

| Command | Result |
|---|---|
| `cargo fmt --all -- --check` | pass |
| `cargo clippy --release --lib --bins -F debug,sync-test -- -D warnings` | exit 0, no warnings |
| `cargo clippy --all-targets -F debug,sync-test,l2,l2-sql --workspace --exclude ethrex-prover --exclude ethrex-guest-program --release -- -D warnings` | exit 0 (only cargo's future-incompat note for `proc-macro-error2`) |
| `cargo test --release --workspace --exclude ethrex-prover` | exit 0: 2,628 passed, 0 failed, 11 ignored over 58 test binaries and doc-test sets. `ethrex_tests`: 1,454 passed, 1 ignored |
| `cd tooling && cargo check --release -p leansphincs_sender -p ef_tests-blockchain` | pass |
| `cargo test --release -p ethrex-crypto --features leansphincs-aggregation,c-kzg --lib -- leansphincs` | 4 passed |

- The 11 ignored are one test marked manual (`getpayload_latency_under_sustained_mempool_inflow`) and doc-tests marked `ignore`; none are mine.
- Commits 1 to 3 were not each run through the full suite. Commits 1 and 2 got fmt plus clippy on `ethrex-crypto` with the feature on; commit 3 got the tooling check.
- New tests: 34. Fifteen end-to-end in `test/tests/blockchain/eip8288_tests.rs`, three in `test/tests/levm/eip8288_tests.rs`, and 16 unit tests in `block.rs`, `genesis.rs`, `transaction.rs`, `dependency_proof.rs` and `rpc/types/payload.rs`.
- All five requested groups are covered, each rejection on both import paths (`add_block`, `add_block_pipeline`), plus `INVALID` through `engine_newPayloadV5`.
- Existing test files were touched only by one mechanical line, `dependency_proof: None,`, in `BlockBody` literals: `l1_tx_type_tests.rs`, `logs_bloom_tests.rs`, `typed_zero_transaction_tests.rs`, `wrong_chain_id_tests.rs`, `frame_tx_validation_tests.rs`, `ssz_round_trip.rs`, `store_tests.rs`. The same line went into five in-crate test literals. No assertion changed.

One milestone-1 test conflicts with the task: `dependency_witnesses::tests::a_later_fork_scheduled_without_hegota_still_requires_witnesses` schedules only `lstar_time` and expects an LStar block with an empty witness list to fail with `DependencyWitnessesCountMismatch`. LStar is the only fork after Hegota, so its premise is the rule this milestone changes. I kept it unchanged and passing: from LStar `validate_dependency_witnesses` returns early only when the block has no list, and a list an LStar block still carries is checked as before, after which the proof check rejects the block for carrying one. The mirror test for the proof is `a_chain_that_schedules_lstar_without_hegota_still_requires_the_proof`. I sent you this earlier; say if you would rather have the test rewritten.

## 3. Decisions beyond DESIGN.md and EIP-8288, and ambiguities found

**Decisions**
1. **Header order.** `dependency_proof_hash` and `block_deps_hash` follow `burned_fees`. A header never has them together with `dependency_witnesses_hash`, and the integer between keeps positional decoding unambiguous.
2. **Genesis in LStar.** A chain that starts in LStar has no proof fields and no witness list in its genesis block. The genesis header has no `burned_fees`, and without it the two hashes would decode as the Hegota commitment. This changes the genesis hash of LStar-at-genesis chains relative to milestone 1, which gave them the witness commitment.
3. **Body encoding.** `dependency_proof` is the last optional item of `BlockBody`, a byte string after the witness list, so storage and `BlockBodies` carry it with no new message. `validate_block_body` checks it against the header, so a peer that serves a wrong proof fails at download, not at import.
4. **Block size.** The proof is excluded from EIP-7934's size check, from the builder's size accounting, and from the `size` field of `eth_getBlockByNumber`.
5. **Fork-shape rules.** A witness list from LStar and a proof before LStar are each invalid, both by header rule and by an explicit body check, because `add_block` does not run `validate_block_body`.
6. **Engine API reading.** From LStar an absent `dependencyProof` is the empty proof; before, absent or empty means none and a non-empty one is kept so the block is rejected. The 1 MiB bound is checked before the proof is hashed. V1 to V4 handlers now pass the real fork instead of `false`; this changes nothing before Hegota.
7. **Payload bodies.** `dependencyProof` is omitted for blocks before LStar; EIP-8288 says `null`. Emitting `null` would change responses on every existing chain.
8. **When the proof is made.** Once, at the end of `build_payload_loop` (so inside `engine_getPayload`), on a blocking thread, and immediately in the one-shot `build_payload` and `build_payload_with_transactions`. A failure fails the build.
9. **Prover warm-up.** `initiate_payload_build` calls `leansphincs_aggregation_setup` on a blocking thread for LStar payloads, as the shared module's doc suggests.
10. **Gas API.** A frame transaction has no gas limit field, so the gas functions gained fork-taking variants (`mandatory_gas_at`, `max_gas_at`, `fee_budget_at`, `Transaction::gas_limit_at`, `effective_gas_tip_at`, `check_2d_gas_allowance_at`, `RpcReceiptTxInfo::from_transaction_at`). The fork-less names keep Hegota's values so existing tests compile unchanged.
11. **Where the fork is threaded.** VM, block gas accounting, admission, builder reservation, ordering and pool filter, and RPC receipts.
12. **Proof gas on both sides.** The proof gas is in the mandatory costs, so it is on both sides of `max_gas`, as the witness gas was.
13. **Verification is exact.** A proof of the block's dependencies plus one more claim is rejected (tested), following `leansphincs_aggregate_verify`.
14. **No new metrics.** A `debug!` line reports proving time and proof size.

**Ambiguities and contradictions**
- **`block_deps_hash` is not what the proof commits to.** leanVM's aggregate verifies against the claim list and exposes no digest input. The header field is therefore checked beside the proof, and the rationale's "a verifier holding the header and the proof can check it without the transactions" does not hold here. `DEPS_HASH` and `AGGREGATED_VK` are "TBD".
- **No sync path for the proof.** The proof is "not in the block body" and "stored separately", yet no devp2p message is defined for a syncing node, although the rationale sizes it for "a single 2 MiB eth response".
- **Header position.** "Appended to the header" does not say where relative to other pending fields (`burned_fees`, the Hegota commitment).
- **`INVALID` versus verifier failure.** The EIP separates an invalid proof (`INVALID`) from a verifier that fails to run (must not be `INVALID`). A boolean verifier cannot tell the two apart, and "malformed" is listed under `INVALID`.
- **Floor side of the gas rule.** `dependency_proof_gas` "is added to the intrinsic gas" does not say whether it also enters EIP-8141's `calldata_floor_gas` side. If it did not, a floor-bound transaction would not pay it, and these transactions are floor-bound.
- **Gas changes for signed transactions.** Because `max_gas` is derived, changing the intrinsic charge at a fork changes `max_gas`, `required_max_fee` and `GASPRICE` of already-signed transactions. A transaction with 17 or more declarations of one dependency costs more after the fork (17 × 30,000 > 495,360) and could become invalid with a tight `max_fee`.
- **Naming.** A leanSPHINCS triple pays `LEANSPHINCS_VERIFICATION_GAS` (3,000) in its frame and `LEANSTARK_VERIFICATION_GAS` (30,000) as its proof share.
- **Proving on the proposal path.** With builder-only aggregation, proving sits inside `getPayload`. The EIP's mempool aggregation, out of scope here, is what would amortize it.
- **EIP-8504** defines no witness gas, so "replaced by" compares an ethrex choice with an EIP rule.

## 4. Milestone-1 code from LStar on

| Milestone-1 code | Status from LStar |
|---|---|
| `transaction.rs`: proof frame, static constraints, `Dependency`, `dependencies`, `block_dependencies`, `ProofWrapper`, `MAX_SIGS_PER_TX` | reused unchanged |
| `transaction.rs`: `LEANSPHINCS_WITNESS_GAS`, `dependency_witness_gas` | bypassed (`dependency_gas(fork)` selects `dependency_proof_gas`); still charged in Hegota |
| `transaction.rs`: `mandatory_gas`, `standard_gas_limit`, `calldata_floor_total`, `max_gas`, `fee_budget`, `effective_gas_tip` | modified: bodies moved to `_at(fork)` variants; old names delegate with Hegota |
| `block.rs`: `dependency_witnesses`, `dependency_witnesses_hash`, `compute_dependency_witnesses_hash`, witness arm of `validate_block_body` | dead (fields are `None`); kept for Hegota |
| `block.rs`: `validate_prague_header_fields`; `genesis.rs`: genesis commitment | modified (gate is Hegota until LStar; new LStar rules) |
| `dependency_witnesses.rs`: `satisfies` | reused unchanged (pool admission) |
| `dependency_witnesses.rs`: `validate_dependency_witnesses` | modified gate; bypassed for a block without a list |
| `blockchain.rs`: `add_dependency_transaction_to_pool`, `admit_dependency_transaction`, `validate_transaction_inner` | reused; only the gas-limit checks take the fork |
| `blockchain.rs`: `execute_block`, `execute_block_pipeline` | modified: also call `validate_dependency_proof` |
| `mempool.rs`: `PooledDependencyWitnesses`, `get_dependency_witnesses`, wrapper functions | reused unchanged |
| `mempool.rs`: `PendingTxFilter`, `transaction_intrinsic_gas` | modified (take the fork) |
| `payload.rs`: `new_dependency_witnesses`, `PayloadBuildContext::dependency_witnesses` | reused unchanged (source of the proof's witnesses) |
| `payload.rs`: `create_payload`, `finalize_payload`, `fill_transactions`, `build_payload_loop` | modified: witness list, its hash and its size accounting are skipped; proof path added |
| `rpc/types/payload.rs`: `dependency_witnesses` fields, `normalize_dependency_witnesses`; `rpc/types/block.rs`: `FullBlockBody::dependency_witnesses` | dead (`None`); kept for Hegota |
| `rpc/engine/payload.rs`: `get_block_from_payload`, `rebuild_block` | modified (`eip8504_active: bool` became `fork: Fork`) |
| `vm.rs`: proof frame execution, prefix simulation | reused unchanged; gas calls take the fork |
| p2p eth/73, `tx_broadcaster`, RPC submission, `leansphincs_sender` | reused unchanged |
| guest `reject_unverified_dependency_witnesses` | reused unchanged |
| `metrics/eip8504.rs` | block witness metrics stop updating; pool, admission and wrapper metrics unchanged |

## 5. Gas and sizes (printed by the tests)

**Transition test** (same account; code hash and storage root asserted equal at blocks 0, 1 and 2):

| Transaction | Block | Gas |
|---|---|---|
| nonce 0 | Hegota | 519,153 |
| nonce 1, signed and admitted while the head was Hegota | LStar | 53,793 |

- The difference is 465,360 = 495,360 − 30,000.
- Both transactions are bound by the calldata floor: mandatory costs plus 64 gas for each of the 162 data bytes.
- The witness in the pool before block 2 is asserted to be the signature made before the fork.

**Block of 3 transactions, 5 declared triples, 4 distinct dependencies** (two share an explicit-message dependency):

| | RLP block | Signature data | Gas used |
|---|---|---|---|
| Hegota | 32,715 bytes | 30,960 bytes of witnesses, included in the RLP block | 2,560,467 |
| LStar | 1,780 bytes | 229,448-byte proof, outside the RLP block | 233,667 |

At four signatures the LStar block is about seven times larger in bytes (231,228 against 32,715) and uses about 11 times less gas. One proof weighs about as much as 30 witnesses.

## 6. Not done, and limits

- **Fork not threaded everywhere.** These still use Hegota's values: the L2 sequencer's 2D gas pre-check, `Transaction::gas_limit()` where RPC displays a pending frame transaction's `gas`, `eth_feeHistory` rewards, the gas tip estimator, and prewarm ordering. They are display or heuristics, not validity.
- **`getPayload` lock.** `get_payload` holds the payload-list mutex while the build task finishes, as before, and the proof is now made inside that wait. A `forkchoiceUpdated` with attributes arriving meanwhile waits; block import, the mempool and the store are not locked.
- **No cap on dependencies per block.** Proving time grows with the block.
- **Stateless L1 program.** It rebuilds headers from the SSZ `NewPayloadRequest`, which has neither the Hegota list nor the proof, so it cannot rebuild such headers. That predates this change; the guest still rejects blocks with proof frames.
- **Not touched.** The consensus-layer side and the `pq-el-devnet-0` config were not touched, and no EF or hive fixtures exist for this block. No benchmarks were run, as instructed; proving time was not measured.

Files to start from:
- `<checkouts>/ethrex-wt/pqx-a1-m2/crates/blockchain/dependency_proof.rs`
- `<checkouts>/ethrex-wt/pqx-a1-m2/crates/common/types/block.rs`
- `<checkouts>/ethrex-wt/pqx-a1-m2/crates/blockchain/payload.rs`
- `<checkouts>/ethrex-wt/pqx-a1-m2/test/tests/blockchain/eip8288_tests.rs`
- `<checkouts>/ethrex-wt/pqx-a1-m2/docs/eip-8504.md` (section "LStar: one proof for the block")
