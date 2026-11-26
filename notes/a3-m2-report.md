# Alternative 3, milestone 2: port report (2026-11-26)

Milestone 2 is ported to `pqx-a3-m2` as five signed local commits on top of `24d7d20cf`. Every check passes on the final tree, the worktree is clean, and nothing was pushed.

## 1. Commits

| Hash | First line | Signature |
|---|---|---|
| `d1295eec4` | Add aggregation of leanSPHINCS signatures into one proof to ethrex-crypto. | yes |
| `b6eaff4c3` | Format the leanSPHINCS aggregation module with rustfmt. | yes |
| `879684927` | Lock the crates of leanVM's aggregation in the tooling workspace. | yes |
| `ca77b4239` | Carry EIP-8288's dependency proof in the block from LStar, in place of the witness list. | yes |
| `7ef07fd96` | Document the LStar block in the EIP-8504 notes: … | yes |

- Each commit has a `gpgsig` SSH signature header. `git log --format=%G?` prints `N` because no `allowedSignersFile` is configured, as on `pqx-a1-m2`.
- The first three are clean cherry-picks with their original messages.
- `crates/common/crypto/leansphincs_aggregation.rs` is byte-identical to `m2/leansphincs_aggregation.rs` (`cmp`).

## 2. Tests and lint (all on `7ef07fd96`)

| Command | Result |
|---|---|
| `cargo fmt --all -- --check` | pass |
| `cargo clippy --release --lib --bins -F debug,sync-test -- -D warnings` | exit 0, no warnings |
| `cargo clippy --all-targets -F debug,sync-test,l2,l2-sql --workspace --exclude ethrex-prover --exclude ethrex-guest-program --release -- -D warnings` | exit 0 (only cargo's future-incompat note for `proc-macro-error2`) |
| `cargo test --release --workspace --exclude ethrex-prover` | exit 0: 2,630 passed, 0 failed, 11 ignored over 58 result sets; `ethrex_tests` 1,456 passed, 1 ignored |
| `cd tooling && cargo check --release -p leansphincs_sender -p ef_tests-blockchain` | pass, `tooling/Cargo.lock` unchanged by it |
| `cargo test --release -p ethrex-crypto --features leansphincs-aggregation,c-kzg --lib -- leansphincs` | 4 passed |

- **Ignored:** the 11 are the manual latency test and ten doc-tests marked `ignore`; none are from this change.
- **New tests:** 34, the same set as `bee5a4f3f`: 15 in `test/tests/blockchain/eip8288_tests.rs`, 3 in `test/tests/levm/eip8288_tests.rs`, 16 unit tests.
- **Existing tests:** existing test files changed only by the mechanical `dependency_proof: None` line. `a_later_fork_scheduled_without_hegota_still_requires_witnesses` is unchanged and passes, with the mirror test `a_chain_that_schedules_lstar_without_hegota_still_requires_the_proof` beside it.
- **Per-commit checks:** the full suite, both clippy runs and the tooling check ran on the feature tree before its commit and again on the final tree. The first three commits were not checked individually.

## 3. Where the port was not mechanical

Of the 44 files of `bee5a4f3f`, 33 are byte-identical to `pqx-a1-m2` and 7 received identical hunks on a different base. The rest:

- **`transaction.rs`, textual conflict.** The doc comment and signature of `mandatory_gas` conflicted; I took the fork-taking `mandatory_gas_at(fork)` with its comment. This was the only conflict git reported.
- **`transaction.rs`, `dependency_proof_gas`.** It merged cleanly but called `frame.is_proof()`, which does not exist here. It now counts the entries of `self.signatures` with scheme `FRAME_SIG_SCHEME_LEANSPHINCS`, duplicates included, times `LEANSTARK_VERIFICATION_GAS`. The docs of that function and of the constant say "LEANSPHINCS entry of its signature list".
- **`transaction.rs`, unit test.** It used the `proof_frame` helper, absent here. It is rewritten with this branch's `dependency_tx` (four entries, two dependencies) and renamed `…_share_of_the_proof_per_entry_from_it`. It also asserts that the 3,000 per entry is charged beside the dependency charge.
- **`dependency_proof.rs`.** The LStar-without-Hegota test built a mode-4 frame with `PROOF_FRAME_MODE`. It now builds a `[VERIFY]` transaction with one `LEANSPHINCS` entry with empty `msg`. Two comments were reworded from "proof frame" to signature-list entries.
- **`test/tests/blockchain/eip8288_tests.rs`.** `dependency_transaction` is `[VERIFY, SENDER]` with `dependency_entries(...)` as the signature list and the validation frame pointed at entry 0, as in this branch's `eip8504_tests.rs`. Nothing else in the file changed beyond the header and one comment.
- **`test/tests/levm/eip8288_tests.rs`.** `transfer` takes the entries, and the pinned numbers are this branch's:
  - Fixed cost is 12,000 + 2×475 + 3,000, data cost 672, giving 511,982 at Hegota and 46,622 at LStar.
  - The assertion on the proof frame's receipt is replaced by "two frame receipts, identical under both forks".
  - The per-declaration test is `proof_gas_is_charged_for_every_leansphincs_entry`; one more entry costs 30,000 + 3,000 + 32×64.
- **Docs.** The docs commit applied cleanly; I then adapted it:
  - The Gas bullet of the LStar section is per `LEANSPHINCS` entry, with this branch's numbers.
  - The opening note now says the witnesses sit in the block only until LStar and that each entry pays its share of the proof from it.
- **Feature commit message.** It is the original with "each triple its proof frames declare" replaced by the signature-list wording, plus the sentence that the 3,000 per entry does not change.

## 4. Behaviour different from `pqx-a1-m2`

- **Declaration shape.** Dependencies come from `LEANSPHINCS` signature-list entries; there is no proof frame. This is inherited from `24d7d20cf`.
- **Where the proof gas is counted.** 30,000 per `LEANSPHINCS` entry, duplicates included, instead of per triple of each proof frame. Entries of other schemes add nothing; I added an assertion for that.
- **The 3,000 per declaration.** This comes from `24d7d20cf`, not from this port, but it shows in the numbers. Here it is a mandatory cost, so a floor-bound transaction pays it. On `pqx-a1-m2` it is the proof frame's execution limit, which the floor absorbs. That, the missing frame and the shorter data explain the 3,619 gas between the two branches' single-dependency transactions.

Everything else is the same code: block, header, Engine API, storage, `BlockBodies`, builder, validation, error types and the fork-taking gas functions.

## 5. Gas and sizes (printed by the tests)

Transition test, same account, with code hash and storage root asserted equal at blocks 0, 1 and 2:

| Transaction | Block | Gas |
|---|---|---|
| nonce 0 | Hegota | 515,534 |
| nonce 1, signed and pooled while the head was Hegota | LStar | 50,174 |

The difference is 465,360 = 495,360 − 30,000. Both are bound by the calldata floor.

Block of 3 transactions, 5 entries, 4 distinct dependencies (two share an explicit-message dependency):

| | RLP block | Signature data | Gas used |
|---|---|---|---|
| Hegota | 32,342 bytes | 30,960 bytes of witnesses, inside the RLP block | 2,551,514 |
| LStar | 1,407 bytes | 232,216-byte proof, outside the RLP block | 224,714 |

## 6. Diff size

- `git diff --shortstat 24d7d20cf..HEAD`: 51 files changed, 3,833 insertions(+), 109 deletions(-)
- `git diff --shortstat 24d7d20cf..HEAD -- crates cmd`: 32 files changed, 1,774 insertions(+), 97 deletions(-)

## 7. Not done

Nothing in the task was left out. The limits listed in section 6 of the `pqx-a1-m2` report apply unchanged.

Two things I noticed and left alone, both from `24d7d20cf`:
- Some comments and the body of `docs/eip-8504.md` still say "proof frames"; the note at the top of the document covers this.
- Step 5 of "How to use it" in that document quotes about 519,000 gas, where this branch's transaction uses 515,534.

Logs of the final runs are in `/tmp/a3m2/` (`final.log`, `test_full_1.log`, `clippy1.log`, `clippy2.log`).
