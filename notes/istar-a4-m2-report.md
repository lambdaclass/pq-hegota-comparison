## IStar rework on `pqx-a4-m2`: done

All three commits are made, signed and local; the worktree is clean and nothing was pushed. Every gate passes.

Worktree: `<checkouts>/ethrex-wt/pqx-a4-m2`. The resume found the tree clean at `6d64d05e8`, so all the work is from this run.

### 1. Commits

| | Hash | First line | Signed |
|---|---|---|---|
| A | `0de02f663` | "Add the IStar fork between Hegota and LStar. ..." | yes |
| B | `6518f6c06` | "Activate the block with one aggregate proof at IStar, the fork right after Hegota, instead of LStar. ..." | yes |
| C | `3b21a4d25` | "Activate IStar at the genesis block in the adapter of the measurement harness, in place of LStar. ..." | yes |

- Signing commit B failed three times with a signing error, then worked on the fourth attempt. Nothing was committed unsigned.
- While it failed I wrote a `PLAN.md` under `notes/istar-pqx-a4-m2/`; I removed that directory once the commits existed.
- `git log %G?` cannot verify here (no `allowedSignersFile`), so "signed" means each commit object has a `gpgsig` header.

### 2. Gates

| Command | Result |
|---|---|
| `cargo fmt --all -- --check` | pass |
| `cargo clippy --release --lib --bins -F debug,sync-test -- -D warnings` | exit 0 |
| `cargo clippy --all-targets -F debug,sync-test,l2,l2-sql --workspace --exclude ethrex-prover --exclude ethrex-guest-program --release -- -D warnings` | exit 0 |
| `cargo test --release --workspace --exclude ethrex-prover` | exit 0: 2,654 passed, 0 failed, 13 ignored |
| `cd tooling && cargo check --release -p ef_tests-blockchain -p ef_tests-engine` | exit 0 |
| `cd tooling && cargo check --release -p ef_tests-state` | exit 0 |
| `cargo test --release -p ethrex-test --test ethrex_tests -- --nocapture pqx::checks` | 12 passed |
| Smoke `PQX_N=1,16`, no `PQX_FORK` | pass, 10 records |
| Smoke `PQX_N=max PQX_GAS_LIMIT=20000000`, no `PQX_FORK` | pass, 5 records |

- Clippy, the workspace tests and the tooling checks ran on the final tree content before commits B and C existed (B staged, C unstaged). Both smoke runs were repeated on the committed tree (`3b21a4d25`, 0 uncommitted changes) with identical numbers.
- `ethrex_tests` alone: 1,481 passed, 3 ignored. The 13 ignored are one manual latency test, the two harness measurements and ten doc-tests.
- The commit A tree on its own passed the workspace clippy and the `ethrex-common` and `ethrex-rpc` tests. The commit B tree passed `pqx::checks` with the old adapter.
- The aggregation tests went from 22 to 25, all passing.
- Skipped: `verification_microbenchmark`, since the instructions name only the two smoke measurements.

### 3. Commit A: where the fork was added

`git show --shortstat 0de02f663`: `6 files changed, 224 insertions(+), 4 deletions(-)`. Its diff has no mention of proofs, witnesses or aggregation.

`crates/common/types/genesis.rs`:
- `ChainConfig::istar_time` (`istarTime`), with a doc comment.
- `enum Fork`: `IStar = 27`, `LStar = 28`; `From<Fork> for &str` gives "IStar".
- `is_istar_activated` (new).
- `get_fork`, `next_fork`, `get_last_scheduled_fork`, `get_activation_timestamp_for_fork`.
- `get_fork_blob_schedule`, both conditions.
- `post_merge_schedule`, which feeds the startup banner and the gap check.
- `gather_forks`, the fork id.
- Five unit tests: ordering and activation, the JSON key, resolution with and without `lstar_time`, the schedule and gap check, the fork id.

Other files:
- `crates/common/genesis_utils.rs`, `sort_config`: key list.
- `crates/networking/rpc/rpc.rs`, test `admin_nodeinfo_request`: expected JSON.
- `crates/common/types/block_execution_witness.rs`: comment in `amsterdam_chain_config` and test `leaves_post_amsterdam_forks_unscheduled`.
- `tooling/ef_tests/state/runner/revm_runner.rs`, `fork_to_spec_id`: the only other `match` on `Fork` without a wildcard.
- `fixtures/genesis/l1_native.json`: `"istarTime": 0` beside `hegotaTime` and `lstarTime`. No behaviour changes, since that chain is at LStar from genesis.

Checked and left alone:
- Discriminants: nothing persists them. The only numeric uses compare forks within one run (`ef_tests/state/parser.rs`), and the test that pins Hegota at 26 still holds.
- Every other fork gate is an ordinal comparison, so it holds at IStar without change.
- Lists that stop before LStar were not extended: `ef_tests/engine/src/fixture.rs`, `ef_tests/blockchain/fork.rs`, `ethrex-evm/src/t8n/fork.rs`, and `full_schedule()` in `test/tests/common/fork_schedule_tests.rs`.
- Baseline gap, not fixed: LStar is in neither `gather_forks` nor `post_merge_schedule`, so an LStar activation does not enter the fork id or the startup banner. IStar does.

### 4. Header layout and genesis rule

The header gains nothing at IStar, as you said; `claim_witnesses_hash` commits to the new form.

| Fork | Trailing header fields | Version byte |
|---|---|---|
| Hegota | `..., slot_number, claim_witnesses_hash` | `0x00` |
| IStar | `..., slot_number, claim_witnesses_hash` | `0x01` |
| LStar | `..., slot_number, claim_witnesses_hash, burned_fees` | `0x01` |

- **All three decode and validate.** A new unit test, `hegota_istar_and_lstar_headers_roundtrip_and_pass_the_header_rules`, round-trips each shape, pins the trailing bytes, and runs `validate_prague_header_fields` on each. It also checks that a missing commitment is rejected at each of the three forks.
- **Unambiguous.** The commitment is a 32-byte string and `burned_fees` an integer of at most 8 bytes. `burned_fees` stays last, where the baseline puts it. The encode and decode code did not change.
- **End to end.** `an_lstar_block_carries_the_aggregate_proof_and_burned_fees_together` builds an IStar block and then an LStar block on one chain. Both import on both paths and through `engine_newPayloadV5`. The raw form and a flipped proof are rejected at LStar.
- **IStar without LStar.** `the_header_of_an_istar_block_has_no_burned_fees` covers it.
- **Caveat, baseline behaviour.** No import-side rule checks the presence of `burned_fees`, at any fork. "An IStar header has no `burned_fees`" holds because the builder sets it only from LStar and the block hash covers it. I did not add a rule, since EIP-8079 was to be left alone.
- **Genesis.** A chain that starts in Hegota, IStar or LStar has empty `claim_witnesses` and `claim_witnesses_hash = keccak256("")`, because the empty byte string has no version byte. No code change was needed. A new test covers the IStar and LStar starts. The genesis header has no `burned_fees` at any of them, as in the baseline.
- The layout, the genesis rule and the choice below are in `docs/eip-8141-declarative-claims.md`, new subsection "The header, and LStar after IStar". The section and decisions 43, 45 and 56 now say IStar.

### 5. LStar without IStar

Well-formed. Gates compare the fork ordinal with `Fork::IStar`, so such a chain takes IStar's rules when LStar activates, the way this branch already treats Hegota.

- Its LStar blocks carry version `0x01` and the proof; `a_chain_that_schedules_lstar_without_istar_carries_the_proof_from_lstar` pins it.
- The harness checks passed on the commit B tree with the old adapter for this reason.
- This branch has no milestone-1 claims test that schedules only `lstar_time`. The baseline `lstar_block_produces_burned_fees` (Amsterdam and LStar only, empty block) still holds, because `burned_fees` is gated on `is_lstar_activated`.
- No milestone-1 test file was touched. One of them lists `[Amsterdam, Hegota, LStar]` as sample forks and I left it as is.

### 6. Diff size against `7f62ba54d`

- Total: `39 files changed, 8803 insertions(+), 139 deletions(-)`
- `-- crates cmd`: `21 files changed, 1738 insertions(+), 106 deletions(-)`
- The rework alone (`6d64d05e8..HEAD`): 19 files, 992 insertions, 274 deletions; in `crates cmd`, 12 files, 460 insertions, 115 deletions.
- `crates/common/crypto/leansphincs_aggregation.rs` is unchanged.

### 7. Smoke records

Every record's `fork` field reads `IStar`, in both runs. The meta file's `settings.fork` reads `hegota`, because that field echoes the `PQX_FORK` default rather than the chain; no generic change is needed for the records.

`max` at 20M gas:

| Workload | Included / offered | Block RLP | LStar before | Proof bytes | Gas per tx | Stopped by |
|---|---|---|---|---|---|---|
| transfer | 297 / 307 | 374,089 | 374,097 | 323,192 | 66,877 | block gas limit |
| contract_call | 202 / 212 | 311,872 | 311,880 | 276,424 | 97,920 | block gas limit |
| two_claims | 174 / 183 | 364,240 | 364,248 | 323,864 | 114,054 | block gas limit |

- Proof bytes, counts and gas are identical to the LStar run.
- Each block is 8 bytes smaller: the `burned_fees` field, a 7-byte integer and its prefix.
- The empty block is 684 bytes, against 685 before.
- Header RLP is 681 bytes; no raw witnesses; 0 bytes outside the RLP.
- The small run (`n = 1, 16`) is 7 or 8 bytes smaller per block than the LStar numbers, with the same proofs.

The adapter is copied to `harness/adapter-a4-m2.rs`; the worktree file and the copy have the same sha256, `c5650262…`. `lifecycle.rs`, `checks.rs` and `mod.rs` are byte-identical to the shared copies. Outputs are in `/tmp/pqx-a4-istar/` (`final-small`, `final-max`) and logs in `/tmp/istar-a4/`.

### 8. Not done

Nothing in the instructions was left out.

- The adapter's `prepare_genesis` comment said "under this milestone"; I reworded it since I was editing that line. Other wording in the adapter that predates this task ("as in the other alternatives") is untouched.
- A run with `PQX_FORK=lstar` now measures LStar blocks with the proof and `burned_fees`, since the adapter no longer touches `lstar_time`.
