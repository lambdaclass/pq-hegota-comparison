# Harness adapter for Alternative 2, milestone 2: report (2026-11-26)

The a2-m2 adapter is committed and green: 12 of 12 `pqx::checks` pass, the three smoke runs pass, clippy and fmt exit 0, no production code changed.

## 1. Worktree and commit

- Worktree `<checkouts>/ethrex-wt/pqx-a2-m2`, branch `pqx-a2-m2`, commit `e1821ec9f3e597b0372728c03485c55e86564ad8` on top of `bfd371d2f`.
- Signed: the commit has an SSH `gpgsig` header. `git log %G?` prints `N` only because no `allowedSignersFile` is configured here.
- Five paths: the four harness files and the `mod pqx;` line. Not pushed, nothing amended.
- Generic files are identical to `harness/` as of the commit: `lifecycle.rs` `6c0b7a46…`, `checks.rs` `48d4e610…` (your adopted version), `mod.rs` `91384933…`.
- Adapter copied to `harness/adapter-a2-m2.rs` (sha256 `ebe02230…`).

## 2. `pqx::checks`

All 12 ran and passed with the final files. With the original `checks.rs` it was 10 of 12; the two that failed were the hash comparisons (section 4).

No fault is "not expressible" at either layer. Every block case is refused on both import paths.

| Fault | Pool refuses | Block refuses |
|---|---|---|
| Invalid | flipped bit in the proof | flipped bit in the aggregate proof (`InvalidAggregateProof(1)`); flipped bit in a proof that stayed in its transaction |
| Another key | another key signed; another key claimed and signing | aggregate proof of another key's signature (`InvalidAggregateProof(1)`); another key claimed by the stripped frame and proven (`VERIFY frame did not call APPROVE`); both milestone-1 cases with the proof in the transaction |
| Malformed | proof one byte short, one byte long | aggregate proof one byte short, one byte long; stripped frame with `proof_length` 7739 and 7741 (`InvalidStrippedProofFrame`); both milestone-1 cases |
| Missing | frame without a proof; no proof frame; a stripped transaction by RPC and from a peer (`a stripped proof frame is valid only in a block`) | empty aggregate proof beside a stripped frame; proof covering one of two claims (`InvalidAggregateProof(2)`); both milestone-1 cases |
| Mismatch | claim of another message; verifier of another scheme | wrong `aggregate_proof_hash` (`AggregateProofHashNotMatch`); stripped frame claiming another message; stripped frame for the secp256k1 verifier and one with `PROOF_READ_FLAG` (`InvalidStrippedProofFrame`); aggregate proof beside an unstripped transaction (`AggregateProofNotEmpty`); both milestone-1 cases |

- The "milestone-1 cases" put the faulty transaction, with its proof, in an LStar block with an empty aggregate proof, which this branch allows; execution refuses it.
- One caveat: the "one of two claims" case uses a transaction with two proof frames, so the header's gas and roots are still those of the valid one-proof block. The proof is checked before execution, and the expected error pins the reason.
- The aggregate proof with one trailing byte is refused.

## 3. Smoke records (`PQX_FORK=lstar`, fork recorded as `LStar`)

Output is in `/tmp/pqx-a2-m2-smoke/`. Bytes beside the transaction and bytes outside the block's RLP are 0 everywhere. No raw signature remains in any block.

| Workload | N | Canonical tx | Block RLP | Aggregate proof | Gas per tx | Included |
|---|---|---|---|---|---|---|
| transfer | 1 | 7,947 | 202,662 | 201,752 | 519,009 | 1 |
| transfer | 16 | 7,947 | 229,725 | 225,664 | 519,009 | 16 |
| transfer | max, 20M | 7,947 | 261,034 | 252,352 | 519,009 | 38 of 46 |
| contract_call | 1 | 7,950 | 202,657 | 201,744 | 513,009 | 1 |
| contract_call | 16 | 7,950 | 229,093 | 224,984 | 513,009 | 16 |
| contract_call | max, 20M | 7,950 | 259,516 | 250,720 | 513,009 | 38 of 46 |
| two_claims | 1 | 15,786 | 216,160 | 215,144 | 1,018,940 | 1 |
| two_claims | 16 | 15,786 | 277,677 | 271,936 | 1,018,940 | 16 |
| two_claims | max, 20M | 15,786 | 258,047 | 251,360 | 1,018,940 | 19 of 27 |
| eip1559_transfer | 1 / 16 / max | 110 | 806 / 2,488 / 107,085 | 0 | 21,000 | 1 / 16 / 950 of 960 |
| eip1559_contract_call | 1 / 16 / max | 111 | 808 / 2,505 / 23,524 | 0 | 97,920 | 1 / 16 / 202 of 212 |

- Every `max` run was stopped by the block gas limit.
- Header is 688 to 689 bytes; the empty block is 685.
- Where each size ends up:
  - **Submitted form:** `sizes.transaction_canonical_bytes` (equal to the RPC bytes), `peer_exchange_bytes_one_transaction` (3 more), and `signature_bytes_in_transaction` (7,740 per proof).
  - **Proof:** `sizes.block_aggregate_proof_bytes`. It is inside `block_rlp_bytes` and `block_body_rlp_bytes`, and `block_bytes_outside_rlp` is 0, so it is counted once.
  - **Stripped transaction in the block:** 210 bytes (transfer), 213 (contract_call), 315 (two_claims). It is recorded as `one_transaction_consumes` of the limit "EIP-7934 block size from LStar: the block's RLP without its aggregate proof".
- The proof's size is not monotonic in the number of claims: 32 claims gave 271,936 bytes and 38 claims about 251,000.
- Every pass built the same block hash, so the proof bytes are deterministic.

## 4. What did not fit in the generic files

- **Hash matching in `checks.rs`:** fixed by the diff you adopted. `notes/a2-m2-checks-identity.diff` is now redundant and can be deleted.
- **`Submission.transaction` doc comment** says "as a block includes it". Here it is the pooled form; the block holds another encoding. Doc only.
- **Common limit "EIP-7934 block size (RLP), as the client applies it"** uses `facts.block_bytes`, which includes each transaction's share of the proof (6,852 at 38 transactions, 201,977 at 1). This branch leaves the proof out of that check. The adapter adds two entries with the right figures.
- **`capacity.block_bytes_left` and the `out_of_bytes` test** also count the proof. This branch's builder stops for size on pooled sizes, at about 1,055 single-proof transactions (about 548M gas). The harness would label that stop `undetermined`. Not reachable at 200M. Fixing it needs a new `BlockExtras` field saying which bytes the size check excludes; I did not write that diff because it touches every adapter.
- **`threads()`** records `RAYON_NUM_THREADS` and `payload_builder_execution_threads: 1`, but proving runs on the prover's own pool, sized by `LEANVM_NUM_THREADS`. The `RAYON_NUM_THREADS=1` campaign pass therefore does not make block construction single-threaded. Suggested one-liner in `threads()`:
  ```diff
  +        "LEANVM_NUM_THREADS": env_string("LEANVM_NUM_THREADS"),
  ```
- **The micro-benchmark** times one native leanSPHINCS verification. It has no hook for proving or verifying the aggregate proof, which is what import does from LStar.

## 5. Production changes

None.

## 6. Where signatures are verified (`VERIFICATION`)

| Stage | Where | Threads |
|---|---|---|
| Pool admission | native check of each proof, before any state is read; a stripped transaction is refused | calling thread |
| Block construction | execution verifies each proof natively again; then `build_payload` strips and proves | builder's thread for execution; prover's own pool for each tree node |
| Import, `add_block` | one verification of the aggregate proof before execution; stripped proofs are not verified again | calling thread (the leanVM verifier is single-threaded) |
| Import, `add_block_pipeline` | the same, before execution starts | calling thread; `RAYON_NUM_THREADS` only affects proofs that stayed in their frames |

Inherently sequential: the prover builds its tree one node at a time (a leaf per 512 signatures, up to 16 proofs per node) and allows one proof at a time per process.

## (a) Differences from `adapter-a2.rs`

- `MILESTONE = 2`; `prepare_genesis` sets `lstar_time = Some(0)`.
- `VERIFICATION` rewritten for LStar.
- `block_extras` reports the proof, with 0 bytes outside the RLP.
- `limits` gains four entries: proofs per block by gas (not enforced on its own), `MAX_AGGREGATE_PROOF_BYTES`, EIP-7934 as the builder counts it, EIP-7934 at import.
- Faults: the block-layer family against the aggregate proof, the header and the stripped frame, plus the stripped transaction at the pool. The milestone-1 faults are kept, with variant names now ending "in the transaction".
- Transactions, accounts, keys and signatures are unchanged, so the cache is reused.

Three choices you may want to veto:
- `block_extras.witnesses` counts proofs still inside proof frames (0 in every run), although the field's doc says "outside the transactions".
- A small static in the adapter carries the stripped size from `build` to `limits`, because `TxFacts` has no field for it.
- `VERIFIER_PACKAGE` stays `lean_sphincs`; the aggregate prover is `lean_vm` at the same revision and is not in the meta's `verifier`.

## (b) Matching between pool and block

- The client removes an included stripped transaction from the pool by sender and signature hash (`Mempool::remove_frame_transaction_by_sig_hash`); the hash in the block names nothing in the pool.
- `lifecycle.rs` coped unchanged: it compares the RPC's returned hash with the submission's (both the pool's hash) and otherwise matches by count and position.
- `checks.rs` did not cope in two places, now fixed by matching on `compute_sig_hash()`.

## (c) `max` at 20M gas

- transfer: 38 of 46 included; 277,658 gas left against 519,009 needed; proof 252,352 bytes; block RLP 261,034.
- contract_call: 38 of 46; 505,658 left against 610,929 reserved; proof 250,720; RLP 259,516.
- two_claims: 19 of 27 (38 claims); 640,140 left against 1,018,940; proof 251,360; RLP 258,047.
- The proof is about 24% of its 1 MiB bound. About 8 kB of each block is stripped transactions.

## (d) Does the timed construction include stripping and proving?

Yes. `Node::build` times `create_payload` plus `Blockchain::build_payload`, which ends with `PayloadBuildResult::with_aggregate_proof`. That calls `strip_and_aggregate`: `FrameTransaction::strip_proofs` strips, `aggregate_signatures` proves, and the transactions root and `aggregate_proof_hash` are recomputed.

- The node's own loop rebuilds unstripped and proves once at the end on a blocking thread; the harness's direct call does both in one call.
- The prover's one-time setup lands in the first build of the process. With the new `lifecycle.rs` that is always an untimed pass.
