# Harness adapters for Alternative 4, both milestones: report (2026-11-26)

Both adapters are written, checked and committed (signed, local, not pushed). No production code changed and none of the three generic files was edited. Both worktrees carry the generic files as they are now in `harness/` (`lifecycle.rs` `6c0b7a46…`, `checks.rs` `48d4e610…`, `mod.rs` `91384933…`), re-copied after your two updates, with checks, lint and smoke runs repeated on them.

One thing needs your decision: on milestone 1 the record's `capacity.stopped_by` says `undetermined` when `MAX_BLOCK_WITNESS_BYTES` stops the builder, because that field is computed in `lifecycle.rs`. Details and a proposed diff are in section 4.

## 1. Worktree `eip-8141-segregated-claims` (Alternative 4, milestone 1)

- **Commit:** `4e36b45f5` on `eip-8141-segregated-claims`, signed (SSH signature present), parent `cec632319`. Five paths: the four harness files and the `mod pqx;` line.
- **Adapter copy:** `<experiment>/harness/adapter-a4.rs` (same sha256 as the worktree file, `b49de37a…`).
- **Identity:** `ALTERNATIVE_ID = "a4"`, `MILESTONE = 1`, `PROPOSAL = "EIP-8141 with declarative claims"`, scheme, cache namespace and verifier package as in `adapter-a1.rs`.
- **Lint:** `cargo fmt --all -- --check` and the workspace clippy command both exit 0.

### Checks

`pqx::checks`: 12 passed, 0 failed. The lifecycle test ran all five workloads; the migration test passed (migration gas 133,110, authorized transaction gas 68,977, old key refused with EIP-3607). No fault is "not expressible" at either layer.

| Fault | Pool refuses | Block import refuses (both paths) |
|---|---|---|
| Invalid signature | flipped bit, through RPC and from a peer: `does not satisfy its claim` | flipped bit: `ClaimNotSatisfied(0)` |
| Another key | witness by another key: same error; another key claimed and signing: `validation prefix frame reverted` | witness by another key: `ClaimNotSatisfied(0)` |
| Malformed | one byte short or empty: length error; one byte long (RPC and peer): refused by the decoder of the pooled form | short, long, empty: `ClaimNotSatisfied(0)`; version byte `0x01`: `InvalidClaimWitnesses` |
| Missing | bare `tx_body`: refused at decoding; empty witness list (RPC and peer): count mismatch; no claim at all: prefix reverted | empty `claim_witnesses`: `ClaimWitnessesCountMismatch`; `0x00 0xc0`: `InvalidClaimWitnesses` |
| Declared/supplied mismatch | two witnesses for one claim, or a witness without a claim: decoder; one witness for two claims: count mismatch; swapped witnesses, or a signature of another message: not satisfied | two witnesses: count mismatch; header committing to other bytes: `ClaimWitnessesHashMismatch` |

Unlike Alternatives 1 and 3, the wrong header commitment is refused on both import paths, because this branch compares it inside the claim check.

### Smoke records

Canonical transaction and bytes beside it are per transaction; "block RLP" includes `claim_witnesses`; nothing travels outside the RLP (extras = 0).

| Workload | n | Included / offered | Tx bytes | Beside | Block RLP | Witnesses in block (bytes) | Gas per tx |
|---|---|---|---|---|---|---|---|
| transfer | 1 | 1 / 1 | 167 | 7,740 | 8,606 | 1 (7,740) | 66,878 |
| transfer | 16 | 16 / 16 | 167 | 7,740 | 127,290 | 16 (123,840) | 66,878 |
| contract_call | 1 | 1 / 1 | 170 | 7,740 | 8,609 | 1 (7,740) | 97,920 |
| contract_call | 16 | 16 / 16 | 170 | 7,740 | 127,338 | 16 (123,840) | 97,920 |
| two_claims | 1 | 1 / 1 | 226 | 15,480 | 16,408 | 2 (15,480) | 114,054 |
| two_claims | 16 | 16 / 16 | 226 | 15,480 | 252,122 | 32 (247,680) | 114,054 |
| transfer | max, 20M | 270 / 307 | 167 | 7,740 | 2,136,939 | 270 (2,089,800) | 66,876 |
| contract_call | max, 20M | 202 / 212 | 170 | 7,740 | 1,599,529 | 202 (1,563,480) | 97,920 |
| two_claims | max, 20M | 135 / 183 | 226 | 15,480 | 2,122,088 | 270 (2,089,800) | 114,054 |

- RPC form is 7,918 bytes (transfer) and 15,720 (two_claims); the peer form is 3 bytes more; the announcement is 37 bytes. Empty block: 684 bytes.
- Transaction gas limit: 163,746 (transfer), 255,666 (contract_call), 208,510 (two_claims).
- `two_claims` is charged its calldata floor: 114,054 is its `calldata_floor_total`, above its standard cost of 111,656.
- The reference EIP-1559 workloads ran too (950 and 202 at `max`, stopped by gas).
- With your new `fits` path: `two_claims` at n=256 records `fits: false` (135 of 256 included); n=128 fits. Transfer and contract_call fit at 256.

### Where signatures are verified (`VERIFICATION`)

- **Pool admission:** each claim's witness once, natively, on the calling thread, in claim order, before any state is read or the prefix is simulated. Revalidation after a block does not repeat it.
- **Block construction:** none for these transactions; the builder reuses what the pool verified.
- **Import, both paths:** one loop over the block's dependencies on the calling thread before execution. Only execution uses the thread pool on the pipeline path.
- **Inherently sequential:** all of it. The branch verifies a block's witnesses one after another.

## 2. Worktree `pqx-a4-m2` (Alternative 4, milestone 2)

- **Commit:** `6d64d05e8` on `pqx-a4-m2`, signed, parent `63a86fcba`. Same five paths.
- **Adapter copy:** `harness/adapter-a4-m2.rs` (sha256 `e514a689…`, same as the worktree file).
- **Lint:** fmt and clippy exit 0.
- All runs used `PQX_FORK=lstar`. A run without it also records `fork: LStar` and a proof, so `prepare_genesis` does its job.

### Checks

`pqx::checks`: 12 passed, 0 failed, same tests as milestone 1; migration gas figures are identical. The pool cases are the 17 of milestone 1, unchanged. Block faults are stated against the proof; none is "not expressible".

| Fault | Block import refuses (both paths) |
|---|---|
| Invalid signature | bit flipped in the middle of the proof, and in its last byte: `InvalidAggregateProof(1)` |
| Another key | proof made for another key's signature of the same message: `InvalidAggregateProof(1)` |
| Malformed | proof one byte short, one byte long, the raw signature in its place: `InvalidAggregateProof(1)`; proof padded past 1 MiB: `InvalidClaimWitnesses` |
| Missing | no proof (empty `claim_witnesses`): `InvalidAggregateProof(1)`; `0x01 ‖ rlp(["", []])`: `InvalidClaimWitnesses` |
| Declared/supplied mismatch | proof of the claim plus one more, or of another message: `InvalidAggregateProof(1)`; signature as a raw witness beside the proof: count mismatch; raw form under `0x00`: `InvalidClaimWitnesses`; wrong header commitment: `ClaimWitnessesHashMismatch` |

The check block has one transaction with one claim, so "a proof that covers one claim fewer" is no proof at all. A two-claim variant would need a second valid block, which `faulty_blocks` is not given.

### Smoke records

Transaction sizes, RPC, peer and announcement bytes, gas per transaction and gas limits are identical to milestone 1. The block carries no raw witness (0 in every record) and `block_bytes_outside_rlp` is 0: the proof is inside the body, counted once in the block's RLP.

| Workload | n | Included / offered | Block RLP | Proof bytes | Gas per tx |
|---|---|---|---|---|---|
| transfer | 1 | 1 / 1 | 202,174 | 201,296 | 66,878 |
| transfer | 16 | 16 / 16 | 226,999 | 223,584 | 66,878 |
| contract_call | 1 | 1 / 1 | 202,729 | 201,848 | 97,920 |
| contract_call | 16 | 16 / 16 | 228,935 | 225,472 | 97,920 |
| two_claims | 1 | 1 / 1 | 215,537 | 214,600 | 114,054 |
| two_claims | 16 | 16 / 16 | 275,367 | 271,008 | 114,054 |
| transfer | max, 20M | 297 / 307 | 374,097 | 323,192 | 66,877 |
| contract_call | max, 20M | 202 / 212 | 311,880 | 276,424 | 97,920 |
| two_claims | max, 20M | 174 / 183 | 364,248 | 323,864 | 114,054 |

Empty block: 685 bytes. `two_claims` at n=256 (512 signatures) fits: block 383,536 bytes, proof 324,456. Every iteration built the same block (`distinct_blocks_built` = 1).

### Where signatures are verified from LStar

- **Pool admission:** as in milestone 1, natively per witness, on the calling thread.
- **Block construction:** no verification; the builder proves. Proving happens inside `build_payload`, so it is in `timings_ns.block_construction`. One proof at a time in the process, on leanVM's own worker pool (sized by `LEANVM_NUM_THREADS` or the machine's cores, not by `RAYON_NUM_THREADS`).
- **Import, both paths:** one verification of the aggregate proof on the calling thread before execution. The proof verifier is single threaded.
- **Inherently sequential:** the leaves and nodes of the aggregation tree are proven one after another, and the proof verification is one thread.

## 3. What you asked for in addition

**(a) Differences between the two adapters.** The milestone-2 file is the milestone-1 file with these changes; everything else (accounts, transactions, pooled form, admission, pool faults, gas profile) is identical:
- `MILESTONE = 2`, and `prepare_genesis` sets `lstar_time = Some(0)`.
- `block_extras` decodes the LStar form and reports the proof, with `outside_block_rlp_bytes = 0`.
- `limits`: `MAX_BLOCK_WITNESS_BYTES` now consumes 0 per transaction and the "270 witnesses" entry is gone. Added: `MAX_AGGREGATE_PROOF_BYTES`, the builder's 1 MiB reservation, and EIP-7934 as the builder counts it with that reservation.
- `VERIFICATION` and `faulty_blocks` rewritten for the proof (it uses `aggregate_claim_witnesses` from `ethrex-blockchain`, already public).

**(b) `supports`.** It refuses nothing on either milestone. All three account kinds and all workloads run. `KeyInStorage` reads the key with `SLOAD` and passes it to `HASCLAIM`. The single-key code is byte for byte the branch's own 68-byte account code.

**(c) `max` at 20M gas.**

| Workload | Milestone 1 | Milestone 2 |
|---|---|---|
| transfer | 270: `MAX_BLOCK_WITNESS_BYTES` | 297: block gas limit |
| two_claims | 135 (270 signatures): `MAX_BLOCK_WITNESS_BYTES` | 174 (348 signatures): block gas limit |
| contract_call | 202: block gas limit | 202: block gas limit |

- Milestone 1, transfer and two_claims: `claim_witnesses` is 2,090,615 of 2,097,152 bytes, 6,537 left, and one more witness needs 7,743. Gas was not the reason: 1,943,360 gas left against 163,746 reserved (transfer).
- Milestone 1, contract_call: gas stops it first (220,160 left against 255,666 reserved), at 202 witnesses.
- Milestone 2: gas stops all three (137,654 left against 163,746 for transfer).
- At the campaign's 200M all three leanSPHINCS workloads should hit the witness bound on milestone 1: the gas would admit about 2,990 transfers, 2,042 contract calls or 1,753 `two_claims` transactions. I did not run it.

## 4. Generic files: what did not fit

**`stopped_by` cannot name a limit of the proposal.** `lifecycle.rs` knows only gas, EIP-7934 and pool size, so the two milestone-1 records above say `undetermined`. The adapter's `limits` does carry it (entry `MAX_BLOCK_WITNESS_BYTES, on the block's claim_witnesses`: 7,743 bytes per transaction, bound 270, equal to `included`), but the field itself is wrong-ish. This diff would fix it without touching any other adapter; I did not compile it, since I may not edit the file:

```diff
     let out_of_bytes = block_bytes + facts.block_bytes > MAX_RLP_BLOCK_SIZE;
+    // A block limit of the proposal's own with no room for one more
+    // transaction: the first enforced one the adapter lists that admits no
+    // more transactions of the workload than were included.
+    let proposal_limit = if prepared.workload.account_kind().is_some() {
+        adapter::limits(&facts)
+            .into_iter()
+            .find(|limit| {
+                limit.enforced
+                    && limit.scope == "block"
+                    && limit
+                        .per_transaction
+                        .filter(|per_transaction| *per_transaction > 0)
+                        .is_some_and(|per_transaction| {
+                            limit.value / per_transaction <= included as u64
+                        })
+            })
+            .map(|limit| limit.name)
+    } else {
+        None
+    };
     let pool_capacity = blockchain_options().max_mempool_size;
     let stopped_by = match size {
         BlockSize::Exactly(_) => None,
         BlockSize::Most if included < offered && out_of_gas => Some("block gas limit"),
         BlockSize::Most if included < offered && out_of_bytes => Some("block size limit"),
+        BlockSize::Most if included < offered && proposal_limit.is_some() => proposal_limit,
```

It is consulted only after the gas and size reasons, so the milestone-1 adapters of Alternatives 1 and 3 are unaffected as I read their limits; the other milestone-2 adapters I have not read.

**Smaller points, no change required:**
- **`checks.rs` update:** `FrameTransaction::compute_sig_hash(&self) -> H256` has that name and signature on both branches; nothing to adapt.
- **Prover threads are not recorded.** The record's `threads` block says `payload_builder_execution_threads: 1`, which is true of execution, but at milestone 2 the proof is made on leanVM's pool. Adding `"LEANVM_NUM_THREADS": env_string("LEANVM_NUM_THREADS")` to `threads()` would capture the setting. This applies to every milestone-2 branch.
- **`VERIFIER_PACKAGE` is one name.** The meta records `lean_sphincs` only; the proof system is `lean_vm`, locked at the same leanVM revision (`92a97c9`), so the recorded revision still identifies it.
- **Shared process.** Builder and importers run in one process, so the importer never pays the one-time build of the proof verifier's program, and the first build pays the prover setup unless a warm-up iteration precedes it.

## 5. Production changes

None, in either worktree.

## 6. One choice to confirm

`verify` calls `ethrex_vm::claims::verify_protocol_dependency`, the call this branch's pool and milestone-1 import make per witness. It wraps `ethrex_crypto::leansphincs::leansphincs_verify`, which the Alternative 1 and 3 adapters time directly, and adds a length check and the concatenation of key, message and witness (7,804 bytes). If the micro-benchmark should time the identical function on every alternative, it is a one-line change in both adapters.

Scratch outputs and logs are in `/tmp/pqx-a4/` (`smoke-m1`, `smoke-m2`, `final-m1-fits`, `final-m2-fits`, `logs`); the two smoke sets were produced on the committed trees with 0 uncommitted changes.
