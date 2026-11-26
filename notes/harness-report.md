# Measurement harness: report of its implementer (2026-11-26, condensed)

Canonical files: `harness/` (README.md has commands, the environment table and the output schema).

## Commits (signed, local) and hashes

| Worktree / branch | Commit | Adapter |
|---|---|---|
| `pqx-a1` | `fb734237e` | Alternative 1, EIP-8504 |
| `eip-8141-proof-frames` | `9d4d82938` | Alternative 2, the PROOF frame proposal |
| `eip-8141-leansphincs-signature-list` | `bce019c45` | Alternative 3, the signature-list proposal |
| `pqx-base` | `e460c708d` | the unmodified chain (secp256k1 frame transaction through the default code) |

Each commit adds only `test/tests/pqx/{mod,lifecycle,checks,adapter}.rs` and the line `mod pqx;`.
Generic files, identical everywhere: `lifecycle.rs` sha256 `2e17cc4b...9c72`, `checks.rs`
`6779b89a...ba7d`, `mod.rs` `91384933...8b28`. Gates on every worktree: fmt, the all-targets clippy,
`cargo test --release -p ethrex-test` (1448 / 1431 / 1450 / 1425 passed), `pqx::checks` 12 passed.
No production code changed.

## What `lifecycle.rs` assumes

- Forks active at genesis (`PQX_FORK=lstar` sets `lstar_time = 0`; verified on A1 and A2). The
  measured block is block 1 on genesis; only the migration check builds two blocks.
- It calls `create_payload` + `Blockchain::build_payload`, `add_block` and
  `add_block_pipeline(block, Some(bal))`. Aggregation is measured only if it happens inside
  `build_payload`, proof verification only if inside the two import calls.
- Block size = `block.encode_to_vec().len() + block_extras().outside_block_rlp_bytes`.
- One sender = one payer = one transaction per block; nonce 0; `VERIFY_GAS_LIMIT` and
  `CALL_GAS_LIMIT` 50,000; the storage workload writes a fresh slot per sender.
- The build has no deadline: no `engine_getPayload` cut, no 12 s limit.
- The migration check assumes EIP-7702 and EIP-8298 `SETCODEFROM` and a 32-byte public key.

## Migration of an existing account (same path on A1, A2, A3; passes on the three)

One EIP-7702 transaction signed by the secp256k1 key, `to == sender`, self-authorization with nonce
1, data = the new 32-byte key. The delegate requires `CALLER == ADDRESS`, stores the key in slot 0
and runs `SETCODEFROM(TEMPLATE)`. Asserted: code hash, slot 0, nonce 2; a type-2 transaction from
the old key is refused (EIP-3607); a transaction authorized by another key of the new scheme is
refused; the one authorized by the new key is included; both blocks import on a fresh node on both
paths. Migration block gas 133,110. Not applicable on the baseline.

## Negative tests (ten per worktree, pool and import, every variant checked against an error text)

invalid signature; signature of another key; malformed or truncated; missing; declared versus
supplied. Variants per alternative are listed in the adapter. Before the harness: A1/A3 had pool
tests for another key, missing and mismatch and a block test for a bit flip and a missing list;
A2 had no test rejecting a block at import for any of the five cases.

## Where the alternatives could not be treated identically

1. Submission and peer forms differ by design (A1/A3: `0x06 || rlp([tx, witnesses])` and a wrapper;
   A2/base: the canonical transaction).
2. Every account reads its declaration at a FIXED position, so the VERIFY frame carries no data on
   any alternative. The branches' own example accounts pass 64 bytes (A1) and 32 bytes (A3) of
   VERIFY data, hence transaction sizes 216 / 144 here against 281 / 175 in the earlier comparison.
3. Verification threading. `add_block`: sequential on all. `add_block_pipeline`: A2 and the
   baseline verify inside transaction execution, on the global rayon pool; A1 and A3 verify every
   witness in one loop on the calling thread before execution, so `RAYON_NUM_THREADS` does not
   help them (smoke: A2 12 ms against A1 48 ms at 14 threads, about equal at 1). Pool admission:
   one thread on all. Builder: A2 and the baseline re-verify while executing; A1/A3 do not.
4. `Blockchain::add_block` does not compare a body with its header (true at baseline too), so a
   block whose header commits to another witness list is imported by `add_block` on A1/A3 and
   rejected by the pipeline; that variant runs on the pipeline only.
5. "Declared versus supplied" means different things per alternative.
6. The baseline cannot express two signatures or the migration.
7. The baseline builds with Rust 1.93.0, the alternatives with 1.97.1; the EIP-1559 reference
   workloads run on every branch, so each has a same-compiler reference.
8. Gas of one transaction varies by a few gas with the key's bytes on A1/A3, not on A2.
9. Limits flagged not enforced: on A1/A3 "witnesses per block <= gas limit / witness gas" (no check
   of its own); the EIP-7825 cap is enforced at execution only, not at pool admission.

## Not done

Not run on Linux before the campaign; peak memory read only on Linux (`VmHWM`); the pipeline's
thread count is derived, not queried; the peer path skips the announce/request round trip; smoke
runs covered N = 1, 16 and max only.

## Smoke numbers (NOT results: laptop, 3 to 5 iterations)

Transfer at the most that fits in 200M gas: baseline 7,677 transactions (26,038 gas each);
A1 383 (521,805); A2 385 (519,009); A3 383 (521,026); all stopped by gas; blocks about 3.0 MB.
One leanSPHINCS verification about 90 microseconds; 256 of them 23 ms on one thread, 2.9 ms on 14.
