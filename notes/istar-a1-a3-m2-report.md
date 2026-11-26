# IStar rework: `pqx-a1-m2` and `pqx-a3-m2`

Both branches now gate the aggregated block on a new `Fork::IStar`, with three signed local commits each. Every gate passes on both final trees, the worktrees are clean, and nothing was pushed.

Things you should know before reading the detail:
- **Header decoder changed.** No field order can make greedy decoding tell a Hegota header (one hash) from an IStar header (two hashes), so the decoder now has one extra rule (section 4).
- **Meta file says `hegota`.** Each record's `fork` field reads `IStar`, but the meta file's `settings.fork` echoes `PQX_FORK`'s default (section 7).
- **Conflicts resolved by hand.** The port to `pqx-a3-m2` hit conflicts in five files, and the equivalent was written by hand. Each place is listed under "Port" for review.
- **Genesis hashes moved.** Any chain that starts in IStar or LStar now has the empty proof's commitments in its genesis header, so its genesis hash differs from the previous head's. That includes `fixtures/genesis/l1_native.json`.

## Common to both worktrees

### 3. Where the fork was added (commit A)

`git show --shortstat` of commit A, on both branches (same patch id): `6 files changed, 186 insertions(+), 5 deletions(-)`.

| File | Place |
|---|---|
| `crates/common/types/genesis.rs` | `Fork::IStar = 27` (`LStar` becomes 28); `From<Fork> for &str` |
| same | `ChainConfig::istar_time` (JSON `istarTime`), `is_istar_activated` |
| same | `get_fork`, `next_fork`, `get_last_scheduled_fork`, `get_activation_timestamp_for_fork` |
| same | `get_fork_blob_schedule` (both branches of it) |
| same | `post_merge_schedule` (feeds `display_config` and `unscheduled_predecessor_forks`) |
| same | `gather_forks` (the fork id) |
| `crates/common/genesis_utils.rs` | `sort_config` key list |
| `crates/networking/rpc/rpc.rs` | expected chain config in `admin_nodeinfo_request` |
| `crates/common/types/block_execution_witness.rs` | comment in `amsterdam_chain_config`, test `leaves_post_amsterdam_forks_unscheduled` |
| `tooling/ef_tests/state/runner/revm_runner.rs` | `fork_to_spec_id` (the only wildcard-free `match` on `Fork` outside `genesis.rs`) |
| `fixtures/genesis/l1_native.json` | `"istarTime": 0` between `hegotaTime` and `lstarTime` |

- New tests: `istar_fork_ordering_and_activation`, `istar_fork_resolution` (before, at and after `istar_time`, with and without `lstar_time`, both at the same time), `istar_is_part_of_the_fork_id`.
- The discriminants are only compared within a process (`tooling/ef_tests/state/parser.rs` casts them to filter); nothing stores them.
- `LStar` is in neither `post_merge_schedule` nor `gather_forks` on the baseline, and I left that alone. So IStar's activation is hashed into the fork id and LStar's still is not.
- Left without IStar, because they do not know LStar either and no fixture names it: the fork-name tables of the EF runners (`tooling/ef_tests/engine/src/fixture.rs`, `tooling/ef_tests/blockchain/fork.rs`, the state runners, `ethrex-evm` t8n, `hive_report`).
- The commit's diff has no mention of proofs, witnesses or aggregation.

### 4. Header layout and genesis rule

| Fork of the block | Fields after `slot_number` |
|---|---|
| Hegota | `dependency_witnesses_hash` |
| IStar | `dependency_proof_hash`, `block_deps_hash` |
| LStar | `burned_fees`, `dependency_proof_hash`, `block_deps_hash` |

- **Encoding order is unchanged**: `dependency_witnesses_hash`, `burned_fees`, `dependency_proof_hash`, `block_deps_hash`. An LStar header keeps the bytes it had, and the baseline's LStar header is a prefix of it.
- **Decoder rule.** Greedy reads took an IStar header's first hash for `dependency_witnesses_hash`. The decoder now reads two hashes with no integer between them as the proof's two commitments:
  ```rust
  (Some(proof_hash), None, Some(deps_hash), None) => (None, Some(proof_hash), Some(deps_hash)),
  ```
  Every decodable byte string still re-encodes to itself. Only struct states that no fork allows fail to round-trip.
- **Genesis.** A chain that starts in IStar or later has `dependency_proof = ""` in the genesis body, both commitments in the genesis header, and no witness list. A genesis header never has `burned_fees`, in LStar either (baseline behaviour, untouched).
- The layout and the genesis rule are written in `docs/eip-8504.md`, under "IStar: one proof for the block" ("Header layout", "Genesis and fork schedule").

### 5. A chain that schedules LStar without IStar

It is not rejected. Forks resolve by ordinal, so LStar implies IStar's rules from LStar's activation: such a chain's blocks carry the proof and `burned_fees`.
- This is the convention the branch already uses for a later fork without Hegota, and it keeps the property that a chain accepting dependency declarations always requires witnesses or the proof.
- Test: `a_chain_that_schedules_istar_or_lstar_alone_still_requires_the_proof` (IStar-only and LStar-only configs).
- The milestone-1 test `a_later_fork_scheduled_without_hegota_still_requires_witnesses` is unchanged and passes for the same reason as before: a witness list a block carries is always held to the block's dependencies. On that chain the proof check would also refuse the block.
- `unscheduled_predecessor_forks` does not flag such a chain, because LStar is not in its list.

### What commit B changed besides names

- Gates: `Fork::has_dependency_witnesses` (`>= Hegota && < IStar`), `Fork::has_dependency_proof` (`>= IStar`), `FrameTransaction::dependency_gas` (`>= IStar`). Everything else follows from those three. `mandatory_gas_at` and friends answer for IStar what they answered for LStar, and the same for LStar (asserted in the unit and levm tests).
- EIP-8079 is untouched: `burned_fees` and EXECUTE stay on `is_lstar_activated` / `Fork::LStar`.
- No guest or metrics change was needed: neither is gated on the fork.
- Reversed test: `genesis_that_starts_in_lstar_has_neither_a_witness_list_nor_a_dependency_proof` became `genesis_that_starts_in_istar_commits_to_the_empty_dependency_proof`, plus `genesis_before_istar_has_no_dependency_proof`.
- Moved to `istar_time` with the same coverage: the 15 block tests and 3 levm tests, and the unit tests in `block.rs`, `transaction.rs`, `dependency_proof.rs`.
- New block tests:
  - `lstar_block_carries_the_dependency_proof_and_burned_fees`: built by the builder, imported on both paths and through `engine_newPayloadV5`; a partial proof is refused.
  - `istar_block_on_a_chain_without_lstar_has_no_burned_fees`.
  - `chain_crosses_istar_and_then_lstar`: Hegota, IStar and LStar blocks on one chain, each header read back from RLP, all three imported on both paths.
- `dependency_proof_header_fields_roundtrip_in_the_shape_of_every_fork` now covers the IStar shape and an LStar header with `burned_fees = 0`.

### 7. Harness

- Every smoke record's `fork` field reads `IStar` on both branches (derived from the genesis after `prepare_genesis`).
- The meta file's `settings.fork` reads `hegota`: `measure_every_configuration` writes `env PQX_FORK` or its default there. Smallest generic change that compiles on all nine branches, not applied:
  ```diff
  @@ lifecycle.rs, Chain::new
               "lstar" => genesis.config.lstar_time = Some(0),
  +            // A fork the adapter activates itself, in `prepare_genesis`.
  +            "istar" => {}
  ```
  With it, `PQX_FORK=istar` labels the meta correctly; on a branch without IStar the records would still say `Hegota`.
- `PQX_FORK=lstar` on these branches now measures a real LStar chain (proof and `burned_fees`).
- Both adapters are copied to `harness/adapter-a1-m2.rs` (`f92de8e2…`) and `harness/adapter-a3-m2.rs` (`86e3200c…`). The three generic files still match the harness directory.
- Two lines I edited in each adapter keep the adapter's existing word "milestone"; I changed only the fork name on them.

### 8. Not done, and limits

- Commits A and B were not each run through the full workspace suite. The full gates ran on the final trees only.
  - `pqx-a1-m2`: A got clippy all-targets, the tooling check and the tests of six crates; B got clippy all-targets, unit tests of five crates, the `eip8288`/`eip8504` tests and `pqx::checks`.
  - `pqx-a3-m2`: A got clippy all-targets; B was tested only together with C.
- `git log --format=%G?` prints `N` because no `allowedSignersFile` is configured; each commit has a `gpgsig` header.
- The verification micro-benchmark was not run (not in the gate list).
- Scratch: logs in `/tmp/istar-rework/logs`, smoke records in `/tmp/istar-rework/out-{a1,a3}-{n,max}`.

## `pqx-a1-m2` (`<checkouts>/ethrex-wt/pqx-a1-m2`)

### 1. Commits (all three signed)

| Hash | First line |
|---|---|
| `d55b54947` | Add the IStar fork between Hegota and LStar. |
| `541864c84` | Carry EIP-8288's dependency proof in the block from IStar, the fork that follows Hegota, where it was gated on LStar. |
| `e9ace61cb` | Activate IStar at genesis in the adapter of the measurement harness, where it activated LStar. |

### 2. Gates on the final tree

| Command | Result |
|---|---|
| `cargo fmt --all -- --check` | pass |
| `cargo clippy --release --lib --bins -F debug,sync-test -- -D warnings` | exit 0 |
| `cargo clippy --all-targets -F debug,sync-test,l2,l2-sql --workspace --exclude ethrex-prover --exclude ethrex-guest-program --release -- -D warnings` | exit 0 |
| `cargo test --release --workspace --exclude ethrex-prover` | 2,647 passed, 0 failed, 13 ignored (58 binaries and doc sets); `ethrex_tests` 1,469 passed |
| tooling `cargo check --release` | exit 0 |
| `pqx::checks` | 12 passed |
| two smoke measurements, no `PQX_FORK` | both exit 0 |

- Tooling check covered `ef_tests-blockchain`, `ef_tests-engine`, `ef_tests-statev2`, `leansphincs_sender`, `ethrex-evm`, `migrations`, and the standalone `tooling/ef_tests/state`.
- The 13 ignored are one manual latency test, the two harness measurements and ten doc-tests.

### 6. Diff sizes

| Range | Total | `-- crates cmd` |
|---|---|---|
| `897a4fc9e..HEAD` | 61 files, +7965 −112 | 35 files, +2065 −103 |
| `734a67f3d..HEAD` (this task) | 21 files, +939 −302 | 15 files, +423 −126 |

`crates/common/crypto/leansphincs_aggregation.rs` is unchanged and identical to `m2/leansphincs_aggregation.rs`.

### 7. Smoke, `max` at 20M gas (fork `IStar`, all stopped on the block gas limit)

| Workload | Included / offered | Gas left | `max_gas` | Proof bytes | Block RLP | LStar RLP before |
|---|---|---|---|---|---|---|
| transfer | 352 / 362 | 131,888 | 153,237 | 323,576 | 401,040 | 401,048 |
| contract_call | 202 / 212 | 220,160 | 245,157 | 276,392 | 321,761 | 321,769 |
| two_claims | 216 / 225 | 162,344 | 187,017 | 287,096 | 356,296 | 356,304 |
| eip1559_transfer | 950 / 960 | 50,000 | 60,000 | 0 | 107,110 | 107,118 |
| eip1559_contract_call | 202 / 212 | 220,160 | 300,000 | 0 | 23,549 | 23,557 |

- Counts, gas and proof sizes equal the LStar run. The block is 8 bytes smaller: `burned_fees` and its prefix.
- At `n = 1` the difference is 7 bytes (transfer 202,302 against 202,309); the empty block is 717 bytes against 718.
- Gas per transaction is unchanged: 56,443.5, 97,920, 91,841.

## `pqx-a3-m2` (`<checkouts>/ethrex-wt/pqx-a3-m2`)

### 1. Commits (all three signed)

| Hash | First line |
|---|---|
| `ee703f6f1` | Add the IStar fork between Hegota and LStar. |
| `6786c05e1` | Carry EIP-8288's dependency proof in the block from IStar, the fork that follows Hegota, where it was gated on LStar. |
| `44d698aa4` | Activate IStar at genesis in the adapter of the measurement harness, where it activated LStar. |

### 2. Gates on the final tree

Same commands as above: fmt pass, both clippy runs exit 0, tooling check exit 0, `pqx::checks` 12 passed, both smoke runs exit 0. Workspace tests: 2,649 passed, 0 failed, 13 ignored; `ethrex_tests` 1,471 passed.

### Port: what was not mechanical

Commit A applied by cherry-pick with the same patch id. In commit B, ten files and the non-conflicting hunks of the other five applied by cherry-pick. Written by hand:

| File | What differs from the first branch |
|---|---|
| `crates/blockchain/dependency_proof.rs` | comment of `a_chain_that_schedules_istar_or_lstar_alone_still_requires_the_proof` |
| `crates/common/types/transaction.rs` | doc of `LEANSTARK_VERIFICATION_GAS`; test name |
| `docs/eip-8504.md` | Gas bullet; the branch's leading note; one sentence of the new section |
| `test/tests/blockchain/eip8288_tests.rs` | module doc |
| `test/tests/levm/eip8288_tests.rs` | whole file redone on this branch's version (five conflict hunks) |
| `test/tests/pqx/adapter.rs` | the same ten edits, by hand |
| commit B message | one clause |

- `dependency_proof.rs`: the comment says "dependency declarations" and "transactions" where the first branch says "proof frames"; the transaction the test builds is this branch's own.
- `transaction.rs`: the doc keeps "for each LEANSPHINCS entry of its signature list"; the test is `…_per_entry_from_it`.
- `docs/eip-8504.md`: the Gas bullet keeps this branch's wording and numbers (515,534 and 50,174). The leading note had three LStar mentions and the section anchor, which the first branch's doc does not have. The new section says "a chain that accepts dependency declarations".
- `levm/eip8288_tests.rs`: keeps this branch's numbers (46,622), its `dependency_entries` helper and its comparison of frame receipts across forks; the IStar-equals-LStar assertions were added the same way.
- Commit B message: "for each LEANSPHINCS entry of its signature list" in place of "for each declared triple".

The final trees of the two branches differ in the same 22 files as before the rework, by nearly the same line counts.

### 6. Diff sizes

| Range | Total | `-- crates cmd` |
|---|---|---|
| `24d7d20cf..HEAD` | 61 files, +7988 −115 | 35 files, +2077 −103 |
| `dad2ab9a6..HEAD` (this task) | 21 files, +950 −310 | 15 files, +424 −127 |

`leansphincs_aggregation.rs` is unchanged and identical to the `m2` copy.

### 7. Smoke, `max` at 20M gas (fork `IStar`, all stopped on the block gas limit)

| Workload | Included / offered | Gas left | `max_gas` | Proof bytes | Block RLP | LStar RLP before |
|---|---|---|---|---|---|---|
| transfer | 357 / 367 | 127,766 | 152,494 | 324,664 | 377,513 | 377,521 |
| contract_call | 202 / 212 | 220,160 | 244,414 | 276,872 | 307,697 | 307,705 |
| two_claims | 223 / 232 | 103,214 | 186,006 | 291,304 | 333,063 | 333,071 |

The two EIP-1559 reference rows are identical to the first branch's. Counts, gas and proof sizes equal the LStar run, and each block is 8 bytes smaller.
