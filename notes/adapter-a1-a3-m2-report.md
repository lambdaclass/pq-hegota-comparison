# Milestone-2 adapters for `pqx-a1-m2` and `pqx-a3-m2`

Both adapters are written, tested and committed; `pqx::checks` passes 12 of 12 on each final tree, and clippy and `cargo fmt --check` pass. No production code changed and nothing was pushed.

Three things for you to decide on, all in the generic files or the harness directory, detailed in "Common to both":
- **Fork-less gas limit.** The harness records the Hegota gas limit of a transaction, not the LStar one the builder reserves.
- **Proof counted in the size limit.** The harness's capacity logic counts the proof as part of the EIP-7934 size; these branches do not.
- **README.** `harness/README.md` still lists the old `lifecycle.rs` hash and has no rows for these adapters; I did not edit it.

## Common to both worktrees

**Commits.** Each worktree has two commits instead of one. `lifecycle.rs` and `checks.rs` changed in the harness directory after my first commit, and commits are never amended, so the update is a second commit.

| Worktree | Harness and adapter | Generic-file update | Signed |
|---|---|---|---|
| `pqx-a1-m2` | `1a5655c45` | `734a67f3d` | yes, both |
| `pqx-a3-m2` | `d5937e832` | `dad2ab9a6` | yes, both |

- Each commit has a `gpgsig` SSH header; `git log --format=%G?` prints `N` because no `allowedSignersFile` is configured.
- Committed generic files match the harness directory: `lifecycle.rs` `6c0b7a46…`, `checks.rs` `48d4e610…`, `mod.rs` `91384933…`.
- Adapter copies are `harness/adapter-a1-m2.rs` (`ab7cbad3…`) and `harness/adapter-a3-m2.rs` (`52b07b2e…`), identical to the committed `adapter.rs`.

**What ran, in release mode:**
- `pqx::checks`: 12 passed on each worktree, on the final generic files, run without `PQX_FORK` so the adapter's own LStar activation is what was tested.
- Both smoke measurements (`PQX_N=1,16` and `PQX_N=max PQX_GAS_LIMIT=20000000`, with `PQX_FORK=lstar`) and the micro-benchmark ran on the final `lifecycle.rs`.
- The full workspace suite was not run.

**Proof inside or outside the block's RLP size: inside.**
- `Block::encode` and `BlockBody::encode` write `dependency_proof` as their last optional item. The harness's `block_rlp_bytes` and `block_body_rlp_bytes` therefore already contain it.
- The adapters return `aggregate_proof_bytes = proof.len()` and `outside_block_rlp_bytes = 0`, so `block_exchanged_bytes` counts the proof exactly once.
- Only `Block::length_without_dependency_proof()` leaves it out. That is the size the EIP-7934 check, the builder's size accounting and the RPC `size` field use.
- An empty LStar block is 718 bytes, including the one-byte empty proof.

**Generic files that do not fit these branches** (I did not edit them):

1. **Fork-less gas limit.** `describe` reads `first.transaction.gas_limit()`, which on these branches is `max_gas()` under Hegota rules. The builder reserves `gas_limit_at(LStar)`.
   - `gas.first_transaction_gas_limit` and `capacity.gas_one_more_transaction_reserves` are 465,360 gas too high per dependency (618,597 recorded against 153,237 for the A1 transfer).
   - `stopped_by` was still right in every run, because the gas left was below the true reservation too.
   - The change is a no-op on the milestone-1 and base adapters, which all set `gas.max_gas` from that same function:
   ```diff
   @@ lifecycle.rs, fn describe (lines 1485 and 1540 of 6c0b7a46)
   -        gas_limit: first.transaction.gas_limit(),
   +        gas_limit: first.gas.max_gas,
   -            "first_transaction_gas_limit": first.transaction.gas_limit(),
   +            "first_transaction_gas_limit": first.gas.max_gas,
   ```

2. **Proof counted in the size limit.** `measure_configuration` uses `block.encode_to_vec().len()` as the size EIP-7934 limits.
   - `capacity.block_bytes_left` is low by the proof's encoded size (7,987,560 recorded against 8,311,140 for the A1 transfer `max`).
   - The common limit "EIP-7934 block size (RLP), as the client applies it" has the proof's share in `one_transaction_consumes` (1,138 bytes recorded, 218 counted by the client).
   - `stopped_by` could only be wrong for a block within one proof (at most 1 MiB) of 8 MiB, which gas keeps these workloads far from.
   - The adapters add their own limit entry with the right measure, so I did not need the change. If you want it, it needs a new field that every adapter sets:
   ```diff
   @@ pub struct BlockExtras
        pub outside_block_rlp_bytes: usize,
   +    /// Bytes of the block's RLP encoding that the block size limit does not
   +    /// count, 0 when it counts the whole encoding.
   +    pub rlp_bytes_exempt_from_size_limit: usize,
   @@ fn measure_configuration (line 1967)
   -    let block_bytes = last.built.block.encode_to_vec().len() as u64;
   +    let exempt = adapter::block_extras(&last.built.block).rlp_bytes_exempt_from_size_limit;
   +    let block_bytes = (last.built.block.encode_to_vec().len() - exempt) as u64;
   ```
   `facts.block_bytes` would still include the proof's share; a full fix subtracts it there too.

3. **Smaller points, no diff needed.**
   - `VERIFIER_PACKAGE` takes one name, so the meta records `lean_sphincs` only. The proof verifier is `lean_vm` from the same leanVM revision (`92a97c9`).
   - The micro-benchmark times `adapter::verify`, the native verifier. From LStar only pool admission calls it.

**Choices I made that you may want to revisit:**
- **Transactions are byte-identical to milestone 1.** `max_fee` is still taken over Hegota's `max_gas()`, so the signature hash is unchanged. The milestone-2 commit touched only gas functions in `transaction.rs`, not encoding or the signature hash. Budgeting over LStar's `max_gas` would change every signature hash.
- **"Missing signature" at the block layer is the empty proof.** The check's block has one dependency, so one claim fewer is no claim. The branch's own `block_whose_proof_misses_a_dependency_is_rejected` covers one of two.
- **The proof-size limit has `per_transaction: None`.** One proof per block is not a sum over transactions.
- **No prover warm-up in `prepare_genesis`.** With the new `lifecycle.rs` every fixed size gets an untimed pass and `max` gets the probe, so the one-time prover setup never lands in a timed sample.

**Key cache.** `data/keys-local/leansphincs` was empty; these runs filled it (625 keys, 3,284 signatures, 28 MB).

**Scratch.** The records from the final `lifecycle.rs` are in `/tmp/pqx-m2-adapters/out-a1-r2` and `/tmp/pqx-m2-adapters/out-a3-r2`; logs are in `/tmp/pqx-m2-adapters/logs`.

## `pqx-a1-m2`: Alternative 1, EIP-8504 proof frames, milestone 2

**1. Worktree and commits.** `<checkouts>/ethrex-wt/pqx-a1-m2`, head `734a67f3d` on top of `1a5655c45`, both signed, tree clean.

**2. `pqx::checks`: 12 passed.**
- Lifecycle on two transactions for all five workloads.
- Migration of the externally owned account (migration 133,110 gas, authorized transaction 58,544 gas).
- Ten negative tests. No fault is "not expressible" at either layer.

Pool layer, unchanged from milestone 1:

| Fault | Variants refused |
|---|---|
| invalid | one bit of the witness flipped |
| another key | witness signed with another key; another key declared and signing (prefix reverts) |
| malformed | witness one byte short; one byte long; empty |
| missing | transaction without the wrapper; empty witness list |
| mismatch | two witnesses for one dependency; witness for a transaction with no dependency; peer wrapper stating other dependencies |

Block layer, every variant refused by both `add_block` and `add_block_pipeline`:

| Fault | Variant | Error |
|---|---|---|
| invalid | one bit of the proof flipped | `InvalidDependencyProof(1)` |
| another key | proof of a signature by another key over the same message | `InvalidDependencyProof(1)` |
| malformed | proof one byte short; one byte long; the signature in place of the proof | `InvalidDependencyProof(1)` |
| malformed | proof padded to 1 MiB + 1 | `DependencyProofTooLarge(1048577)` |
| missing | empty proof | `InvalidDependencyProof(1)` |
| missing | no proof in the body | `DependencyProofNotPresent` |
| mismatch | proof of the block's dependency and one more | `InvalidDependencyProof(1)` |
| mismatch | header `dependency_proof_hash` not the proof's | `DependencyProofHashNotMatch` |
| mismatch | header `block_deps_hash` not the dependencies' | `BlockDepsHashNotMatch` |
| mismatch | Hegota witness list beside the proof | `DependencyWitnessesPresent` |

- The verifier answers yes or no, so every proof-level fault gives the same error. The `expected_error` guard cannot tell a flipped bit from a proof of another claim.
- A wrong header commitment is now refused on both paths; at milestone 1 only the pipeline caught it.

**3. Smoke records** (fork `LStar`; witnesses in the block and bytes outside the RLP are 0 in every row):

| Workload | n | Tx bytes | Beside tx | Block RLP | Proof inside it | RLP without proof | Gas per tx | Included / offered |
|---|---|---|---|---|---|---|---|---|
| transfer | 1 | 216 | 7,740 | 202,309 | 201,360 | 944 | 56,445 | 1 / 1 |
| transfer | 16 | 216 | 7,740 | 230,590 | 226,368 | 4,217 | 56,445 | 16 / 16 |
| transfer | max | 216 | 7,740 | 401,048 | 323,576 | 77,468 | 56,443.5 | 352 / 362 |
| contract_call | 1 | 219 | 7,740 | 203,441 | 202,488 | 948 | 97,920 | 1 / 1 |
| contract_call | 16 | 219 | 7,740 | 229,166 | 224,896 | 4,265 | 97,920 | 16 / 16 |
| contract_call | max | 219 | 7,740 | 321,769 | 276,392 | 45,372 | 97,920 | 202 / 212 |
| two_claims | 1 | 314 | 15,480 | 215,170 | 214,120 | 1,045 | 91,841 | 1 / 1 |
| two_claims | 16 | 314 | 15,480 | 276,974 | 271,168 | 5,801 | 91,841 | 16 / 16 |
| two_claims | max | 314 | 15,480 | 356,304 | 287,096 | 69,204 | 91,841 | 216 / 225 |
| eip1559_transfer | 1 | 110 | 0 | 839 | 0 | 838 | 21,000 | 1 / 1 |
| eip1559_transfer | 16 | 110 | 0 | 2,521 | 0 | 2,520 | 21,000 | 16 / 16 |
| eip1559_transfer | max | 110 | 0 | 107,118 | 0 | 107,117 | 21,000 | 950 / 960 |
| eip1559_contract_call | 1 | 111 | 0 | 841 | 0 | 840 | 97,920 | 1 / 1 |
| eip1559_contract_call | 16 | 111 | 0 | 2,538 | 0 | 2,537 | 97,920 | 16 / 16 |
| eip1559_contract_call | max | 111 | 0 | 23,557 | 0 | 23,556 | 97,920 | 202 / 212 |

- Every `max` row stopped on the block gas limit.
- "RLP without proof" is computed from the record by RLP arithmetic, not read from the client.
- LStar `max_gas` (what the builder reserves): transfer 153,237, contract_call 245,157, two_claims 187,017.

**4 and 5.** Generic-file misfits as above. No production change.

**6. Verification, as in `VERIFICATION`:**
- **Pool admission:** each witness verified once, natively, on the calling thread, before the validation prefix is simulated. Unchanged from Hegota.
- **Block construction:** no signature is verified. The builder proves the witnesses the pool verified: leaves of at most 512 signatures, nodes of at most 16 proofs, one after another. Each runs on leanVM's own thread pool, sized from the machine's cores or `LEANVM_NUM_THREADS`, never by `RAYON_NUM_THREADS`.
- **Import, both paths:** one single-threaded verification of the block's proof on the calling thread, before execution.
- **Inherently sequential:** one proof at a time per process (a mutex); leaves and nodes proven in sequence; the import verification is one proof and cannot be split across threads.

**(a) Differences from `adapter-a1.rs`:**
- `MILESTONE = 2`, the module doc and `VERIFICATION`.
- `prepare_genesis` sets `lstar_time = Some(0)`.
- `gas_profile` uses the `_at(Fork::LStar)` variants.
- `block_extras` reports the proof.
- `limits`: the per-transaction gas-cap bound is 30,000 per declared triple. The two "witnesses in a block" entries become three:
  - dependencies bounded only by gas and the proof bound, not enforced; the text says proving time grows with the block and is inside construction;
  - `MAX_DEPENDENCY_PROOF_BYTES`, enforced at import and in the Engine API; a larger proof fails the build;
  - EIP-7934 measured without the proof.
- `faulty_blocks` is rewritten against the proof.
- Accounts, transaction building, the wrapper, peer admission and the pool faults are unchanged.

**(b) `max` at 20M gas:**

| Workload | Included / offered | Gas left | One more reserves | Proof bytes | Signatures proven |
|---|---|---|---|---|---|
| transfer | 352 / 362 | 131,888 | 153,237 | 323,576 | 352 |
| contract_call | 202 / 212 | 220,160 | 245,157 | 276,392 | 202 |
| two_claims | 216 / 225 | 162,344 | 187,017 | 287,096 | 432 |

All three stopped on the block gas limit. The proof is far below the 1 MiB bound and does not grow monotonically with the count.

**(c) Proving is inside the timed block construction.** `Node::build` times `create_payload` plus `Blockchain::build_payload`. The latter ends with `PayloadBuildResult::with_dependency_proof`, which calls `prove_dependencies` and then `leansphincs_aggregate`.

## `pqx-a3-m2`: Alternative 3, signature list, milestone 2

**1. Worktree and commits.** `<checkouts>/ethrex-wt/pqx-a3-m2`, head `dad2ab9a6` on top of `d5937e832`, both signed, tree clean.

**2. `pqx::checks`: 12 passed.** The same variants and errors as the two tables above, at both layers, with none "not expressible". Migration 133,110 gas; authorized transaction 57,765 gas.

**3. Smoke records** (the EIP-1559 reference rows are identical to Alternative 1's; every `max` row stopped on the block gas limit):

| Workload | n | Tx bytes | Beside tx | Block RLP | Proof inside it | RLP without proof | Gas per tx | Included / offered |
|---|---|---|---|---|---|---|---|---|
| transfer | 1 | 144 | 7,740 | 204,069 | 203,192 | 872 | 55,666 | 1 / 1 |
| transfer | 16 | 144 | 7,740 | 228,222 | 225,152 | 3,065 | 55,666 | 16 / 16 |
| transfer | max | 144 | 7,740 | 377,521 | 324,664 | 52,852 | 55,664.5 | 357 / 367 |
| contract_call | 1 | 147 | 7,740 | 203,369 | 202,488 | 876 | 97,920 | 1 / 1 |
| contract_call | 16 | 147 | 7,740 | 227,502 | 224,384 | 3,113 | 97,920 | 16 / 16 |
| contract_call | max | 147 | 7,740 | 307,705 | 276,872 | 30,828 | 97,920 | 202 / 212 |
| two_claims | 1 | 182 | 15,480 | 215,420 | 214,504 | 911 | 89,226 | 1 / 1 |
| two_claims | 16 | 182 | 15,480 | 274,878 | 271,200 | 3,673 | 89,225.2 | 16 / 16 |
| two_claims | max | 182 | 15,480 | 333,071 | 291,304 | 41,762 | 89,223.3 | 223 / 232 |

LStar `max_gas`: transfer 152,494, contract_call 244,414, two_claims 186,006.

**4 and 5.** The same generic-file misfits. No production change.

**6. Verification.** The same four stages and the same sequential points as Alternative 1; the block, builder and import code is shared.

**(a) Differences from `adapter-a3.rs`:** the same set as Alternative 1's, with these in `limits`:
- The per-transaction gas-cap bound is 33,000 per `LEANSPHINCS` entry: the 30,000 proof share plus the entry's own 3,000, which is a mandatory cost here.
- The block-level bound uses the same 33,000.
- The milestone-1 entry "`MAX_DEPENDENCY_PROOF_BYTES` … not applicable at this milestone" becomes the enforced limit.
- The two milestone-2 adapters differ from each other only where their milestone-1 adapters differ, plus those numbers and sources.

**(b) `max` at 20M gas:**

| Workload | Included / offered | Gas left | One more reserves | Proof bytes | Signatures proven |
|---|---|---|---|---|---|
| transfer | 357 / 367 | 127,766 | 152,494 | 324,664 | 357 |
| contract_call | 202 / 212 | 220,160 | 244,414 | 276,872 | 202 |
| two_claims | 223 / 232 | 103,214 | 186,006 | 291,304 | 446 |

All three stopped on the block gas limit.

**(c)** The same as Alternative 1: `Blockchain::build_payload` proves inside the timed call.
