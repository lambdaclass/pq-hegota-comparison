# IStar rework on `pqx-a2-m2`: report

All three commits exist, signed, and every gate passes on the final tree. Nothing was pushed, nothing amended; the worktree is clean.

Worktree: `<checkouts>/ethrex-wt/pqx-a2-m2`

## 1. Commits

| # | Hash | First line | Signed |
|---|---|---|---|
| A | `57c26b17f` | Add the IStar fork between Hegota and LStar. | yes |
| B | `eb9829121` | Activate the aggregate proof of a block at IStar instead of LStar. | yes |
| C | `3aeb032df` | Activate IStar in the adapter of the measurement harness for the PROOF frame proposal. | yes |

- Each has a `gpgsig` header and verifies as good (`%G?` = `G`) against the configured signing key.
- Parents are in order: `e1821ec9f` → A → B → C.
- **At commit B alone, 5 of the 12 `pqx::checks` fail** (the block-layer ones; I ran them: 7 pass, 5 fail). The adapter still schedules only LStar there, and a chain with LStar and no IStar has no aggregated block. They pass from commit C. This follows from the split the instructions prescribe.

## 2. Gates (final tree, commit `3aeb032df`)

| Command | Result |
|---|---|
| `cargo fmt --all -- --check` | exit 0 |
| `cargo clippy --release --lib --bins -F debug,sync-test -- -D warnings` | exit 0 |
| `cargo clippy --all-targets -F debug,sync-test,l2,l2-sql --workspace --exclude ethrex-prover --exclude ethrex-guest-program --release -- -D warnings` | exit 0 |
| `cargo test --release --workspace --exclude ethrex-prover` | exit 0: 2,620 passed, 0 failed, 13 ignored (58 result sets); `ethrex_tests` 1,464 passed, 3 ignored |
| `cd tooling && cargo check --release -p ef_tests-blockchain -p ef_tests-statev2 -p ethrex-evm -p migrations -p ef_tests-engine --all-targets` | exit 0 |
| `cargo test --release -p ethrex-test --test ethrex_tests -- --nocapture pqx::checks` | 12 passed |
| Smoke `PQX_N=1,16`, no `PQX_FORK` | passed, 10 records |
| Smoke `PQX_N=max PQX_GAS_LIMIT=20000000`, no `PQX_FORK` | passed, 5 records |

- Commit A was also checked on its own before committing: the all-targets clippy exits 0, and the workspace tests give 2,614 passed, 0 failed, 13 ignored.
- Commit B's tree was not run through the full gates separately; it differs from the final tree only by the adapter file.
- The verification micro-benchmark was not rerun (it is not in the gate list).
- The clippy, test, tooling and `pqx::checks` gates ran on the uncommitted final tree; committing changed no file. The format check and the two smoke runs were repeated after the commits (the smoke meta records commit `3aeb032df`, no uncommitted changes).

## 3. Where the fork was added (commit A)

`git show --shortstat 57c26b17f`: 5 files changed, 186 insertions(+), 4 deletions(-).

`crates/common/types/genesis.rs`:
- `ChainConfig::istar_time` (JSON `istarTime`) and `ChainConfig::is_istar_activated`.
- `Fork::IStar = 27`; `LStar` moves to 28. Nothing persists or compares the ordinals as numbers (the only `as u8` uses compare forks with forks, and one test pins Hegota at 26).
- `impl From<Fork> for &str` ("IStar").
- `post_merge_schedule`, which feeds `display_config` and `unscheduled_predecessor_forks`.
- `get_fork`, `get_fork_blob_schedule` (both conditions), `next_fork`, `get_last_scheduled_fork`, `get_activation_timestamp_for_fork`.
- `gather_forks` (the fork id of EIP-2124 / EIP-6122).
- Tests: `istar_fork_ordering_and_activation`, `istar_fork_resolution`, `istar_is_part_of_the_fork_id`.

Other files:
- `crates/common/genesis_utils.rs`, `sort_config`: key list.
- `crates/networking/rpc/rpc.rs`, test `admin_nodeinfo_request`: expected chain-config JSON.
- `crates/common/types/block_execution_witness.rs`: comment in `amsterdam_chain_config` and test `leaves_post_amsterdam_forks_unscheduled`.
- `tooling/ef_tests/state/runner/revm_runner.rs`, `fork_to_spec_id`: the one `match` on `Fork` without a wildcard outside `genesis.rs`.

Two things to know about the baseline:
- LStar is absent from `gather_forks` and from `post_merge_schedule`, so it takes no part in the fork id or in the displayed schedule. I left that as it is; IStar is in both, as Hegota is.
- Everything that holds from Hegota is an ordinal comparison (`>= Fork::Hegota`, `active_since_fork`), so it holds at IStar with no edit. The `ef_tests` fork lists stop at Hegota and have no LStar entry; I did not add IStar to them.

## 4. Header layout and genesis rule

Wire order of the trailing fields is now `…, slot_number, aggregate_proof_hash, burned_fees` (it was `burned_fees, aggregate_proof_hash`). The struct field moved to match.

| Header | Fields after `requests_hash` |
|---|---|
| Hegota | `block_access_list_hash`, `slot_number` |
| IStar | the same, then `aggregate_proof_hash` |
| LStar | the same, then `aggregate_proof_hash`, `burned_fees` |

- The three shapes decode by position alone: each fork appends its field. `burned_fees` stays after `slot_number` and last, as in the baseline.
- `aggregate_proof_hash` is required from `istarTime` and forbidden before. An IStar header has no `burned_fees`.
- **Genesis:** a chain that starts in IStar has `aggregate_proof = Some(empty)` in its genesis body and the hash of the empty byte string in its genesis header. A genesis block has no `burned_fees`, also when the chain starts in LStar (baseline behaviour, unchanged).
- The layout, the genesis rule and the LStar-without-IStar case are written in `docs/eip-8141.md`, section "IStar: stripped proofs and the aggregate proof".

## 5. A chain that schedules LStar without IStar

I chose to accept it as the baseline LStar chain: EIP-8079 only, no aggregate proof.

- Every block rule of the aggregated block is keyed on `is_istar_activated`: header field, body item, `validate_aggregate_proof`, the builder, the guest's empty proof.
- Its header is `…, slot_number, burned_fees`, byte for byte as before. The decoder tells it from an IStar header by the item's length: the fees are an integer of at most 8 bytes, the commitment is 32 bytes.
- A stripped frame or an aggregate proof makes one of its blocks invalid (`StrippedProofFramePresent`, `AggregateProofHashPresent`).
- The baseline tests that schedule only `lstar_time` (`lstar_block_produces_burned_fees`, the `burned_fees_tests` in `levm/mod.rs`, `burned_fees_header_roundtrip_and_hash`) pass unchanged, and `fixtures/genesis/l1_native.json` is untouched.
- **One caveat:** the VM's gate is `fork < Fork::IStar`, an ordinal, so on such a chain the VM alone would not refuse a stripped transaction. The block check refuses it before execution on every import path, and the pool, the builder and the guest refuse it at every fork. A code comment and the docs say so.

Tests for this: `a_chain_that_schedules_lstar_without_istar_carries_no_aggregate_proof` (unit), `chain_that_schedules_lstar_without_istar_has_no_aggregate_proof` (builder plus three import paths), and the fourth shape in the header round-trip test.

## 6. Diff size

`git diff --shortstat f9256461a..HEAD`:
- Total: 60 files changed, 9,311 insertions(+), 57 deletions(-).
- `-- crates cmd`: 33 files changed, 2,092 insertions(+), 56 deletions(-).

The rework itself (`e1821ec9f..HEAD`): 19 files, +1,075 −324; within `crates cmd`: 14 files, +488 −137. `crates/common/crypto/leansphincs_aggregation.rs` is unchanged.

## 7. Smoke records

Every one of the 15 records has `fork = "IStar"`. Output is in `/tmp/pqx-a2-m2-istar-smoke/`.

`max` at 20M gas, with the earlier LStar figure in parentheses where it differs:

| Workload | Included | Block RLP | Header | Aggregate proof | Gas per tx |
|---|---|---|---|---|---|
| transfer | 38 of 46 | 261,026 (261,034) | 681 (689) | 252,352 | 519,009 |
| contract_call | 38 of 46 | 259,508 (259,516) | 681 (689) | 250,720 | 513,009 |
| two_claims | 19 of 27 | 258,039 (258,047) | 681 (689) | 251,360 | 1,018,940 |
| eip1559_transfer | 950 of 960 | 107,077 (107,085) | 681 (689) | 0 | 21,000 |
| eip1559_contract_call | 202 of 212 | 23,516 (23,524) | 681 (689) | 0 | 97,920 |

- All stopped by the block gas limit. Body bytes, proof bytes, gas and inclusion counts are identical to the LStar run in all 15 records.
- The only difference is the header: 8 bytes fewer (7 in the two single-transaction EIP-1559 blocks), and the empty block is 684 bytes instead of 685.
- **The meta file's `settings.fork` reads `hegota`**, not IStar: it echoes `PQX_FORK`, which is unset. The per-record field is derived from the chain (`genesis.config.fork(genesis.timestamp)` after `prepare_genesis`), so it is right. Smallest generic diff, not applied; it compiles on branches without the fork because it does not name `istar_time`:
  ```diff
               "hegota" => {}
  +            // A fork the adapter activates itself in `prepare_genesis`.
  +            "istar" => {}
               "lstar" => genesis.config.lstar_time = Some(0),
  -            other => panic!("PQX_FORK must be hegota or lstar, got {other:?}"),
  +            other => panic!("PQX_FORK must be hegota, istar or lstar, got {other:?}"),
  ```

Numbers the tests print, now on IStar: a block of one leanSPHINCS transfer is 897 bytes plus a 202,232-byte proof (905 under the LStar gate; 8,605 in Hegota). On the three-fork chain the headers are 644 bytes (Hegota genesis), 680 (IStar) and 688 (LStar).

## 8. Not done, and limits

- `tooling/ef_tests/state` is excluded from the tooling workspace and has no lock file, so no gate builds it. The `Fork::IStar` arm in `fork_to_spec_id` was added by inspection only.
- Commit B alone leaves five harness checks failing, as said in section 1.
- I did not touch `lifecycle.rs`, `checks.rs` or `mod.rs`; they still match `harness/` (`6c0b7a46…`, `48d4e610…`, `91384933…`).
- The adapter was copied to `<experiment>/harness/adapter-a2-m2.rs` (sha256 `1c75fd4f…`).

New tests in commit B, beyond the ones moved to IStar:
- `lstar_block_carries_the_aggregate_proof_and_the_burned_fees`: Hegota, then IStar, then LStar; built by the builder, imported on three paths, three rejections.
- `chain_that_starts_in_lstar_carries_the_proof_and_the_burned_fees_from_its_first_block`: includes `engine_newPayloadV5`, which answers `INVALID` without either field.
- `istar_block_carries_the_aggregate_proof_and_no_burned_fees`.
- `chain_that_schedules_lstar_without_istar_has_no_aggregate_proof`.
- Unit tests: the header round trip over four shapes with the prefix property, the header rule with and without LStar, and the genesis rule over seven schedules.
