# Correctness and compatibility tests

What was tested, where, and with what result. "Reported by the implementer" means the number comes
from the report of the run on the implementation machine (files in `notes/`), not
from a run repeated for this experiment. The harness's checks were also run on the measurement host
before every measurement, and the regression runs were made for this experiment.

## 1. Each branch's own test suite and lint

Full workspace suite (`cargo test --release --workspace --exclude ethrex-prover`) on the final
tree of each branch, with both clippy configurations of the repository and `cargo fmt --check`
passing. Reported by the implementers.

| Tree | Tests passed | Failed | Source |
|---|---:|---:|---|
| Alternative 1, tip (both milestones) | 2,647 | 0 | `istar-a1-a3-m2-report.md` |
| Alternative 2, tip | 2,620 | 0 | `istar-a2-m2-report.md` |
| Alternative 3, tip | 2,649 | 0 | `istar-a1-a3-m2-report.md` |
| Alternative 4, tip | 2,654 | 0 | `istar-a4-m2-report.md` |

At the milestone-1 commits the test crate alone (`cargo test --release -p ethrex-test`) passes
1,448 tests on Alternative 1, 1,431 on Alternative 2, 1,450 on Alternative 3 and 1,425 on the
baseline (`harness-report.md`); Alternative 4's milestone-1 tree passes the workspace suite with
2,602 tests (reported by its implementer after the last milestone-1 change, a size cap on the
pooled form). Each milestone-2 change added tests
of its own: 34 on Alternatives 1 and 3, 44 on Alternative 2, 28 on Alternative 4, before the move
to IStar added a few more.

## 2. The harness's checks, the same on every tree

Twelve tests (`harness/checks.rs`), identical on the nine trees; all twelve pass on each of them,
on the implementation machine and again on the measurement host before each measurement
(`data/life-office-4/logs/<label>.checks.log`).

- **Lifecycle on two transactions per workload**: submission, admission, construction, import on
  both paths; the block holds exactly the transactions submitted (matched by signature hash for
  frame transactions, because one alternative carries a transaction in another encoding in the
  block).
- **Migration of an existing key-derived account** to a leanSPHINCS key: see section 3.
- **Ten negative tests**: five faults at the pool and the same five at block import, each
  rejection checked against the expected error text, followed by the valid transaction or block
  being accepted by the same node. Block cases run on both import paths unless noted.

| Fault | Pool | Block import |
|---|---|---|
| invalid signature | rejected on all four | rejected on all four |
| signature made with another key | rejected | rejected |
| malformed or truncated signature | rejected | rejected |
| missing signature | rejected | rejected |
| what is declared does not match what is supplied | rejected | rejected |

No alternative reported a fault as impossible to express at either layer, at either milestone. At
milestone 2 the block-layer faults are stated against the aggregate proof: a flipped byte, a proof
made for another key or another message, a proof one byte short or long, an empty proof, a proof
that covers one claim more, a wrong header commitment, and, per alternative, its own cases (a
witness list beside the proof on Alternatives 1 and 3; a stripped frame that is not eligible and a
stripped transaction sent to the pool on Alternative 2; the raw form under the old version byte on
Alternative 4). The variants of each alternative are listed in `adapter-*.md` and in the adapters.

One case differs by import path at milestone 1: `Blockchain::add_block` does not compare a block's
body with its header (a property of the baseline client; its callers do), so on Alternatives 1 and
3 a block whose header commits to another witness list is rejected by the pipeline path only.
Alternative 4 checks its commitment inside the claim check and rejects it on both paths, and at
milestone 2 Alternatives 1 and 3 reject a wrong commitment on both paths too.

Before the harness, Alternative 2's branch had no test that rejected a block at import for any of
the five faults; Alternatives 1 and 3 had none for malformed signatures.

## 3. Migration of an existing account

The same path on the four alternatives, at both milestones (the test passes on the eight trees):
one EIP-7702 transaction signed by the account's secp256k1 key, sent to itself, with a
self-authorization; the delegate stores the new 32-byte public key in the account's storage and
runs `SETCODEFROM` (EIP-8298) to adopt the validation code of the alternative. The test asserts the
account's code hash, the stored key and the nonce; that a transaction from the old secp256k1 key is
then refused (EIP-3607); that a transaction authorized by another leanSPHINCS key is refused; that
the transaction authorized by the new key is included; and that both blocks import on a fresh node
on both paths. No other baseline mechanism migrates an existing key-derived account
(`analysis/eoa-migration-primitives.md`). The migration block uses 133,110 gas on every
alternative.

| Authorized transfer after the migration, gas | Milestone 1 | Milestone 2 |
|---|---:|---:|
| Alternative 1 | 523,904 | 58,544 |
| Alternative 3 | 523,125 | 57,765 |
| Alternative 4 | 68,977 | 68,977 |

(Alternative 2's figure is not in the reports; the test passes there too.)

## 4. Transition from milestone 1 to milestone 2

Each branch has tests on one chain with Hegotá at genesis and IStar at a later timestamp. The same
account, with its code hash and storage root asserted equal before and after, authorizes a
transaction in a Hegotá block and another in an IStar block; and a transaction signed and admitted
to the pool before IStar is included after it, with the signature made before the fork. All pass
on the four alternatives. Numbers printed by those tests, reported by the implementers:

| | Alternative 1 | Alternative 2 | Alternative 3 | Alternative 4 |
|---|---|---|---|---|
| Account code and storage across the fork | unchanged | unchanged | unchanged | unchanged |
| Transaction signed before the fork, included after | valid | valid | valid | valid |
| Gas of the same transaction, Hegotá / IStar | 519,153 / 53,793 | 513,009 / 513,009 | 515,534 / 50,174 | 60,878 / 60,878 |
| Transaction hash in the pool and in the IStar block | same | **different** | same | same (asserted) |
| Transaction as submitted / as the IStar block carries it | unchanged | 7,947 bytes / 208 bytes | unchanged | unchanged |

- Alternatives 1 and 3: the difference in gas is 465,360 = 495,360 (the witness charge of
  milestone 1) - 30,000 (EIP-8288's charge per declaration). Because the charge is derived from
  the transaction and not signed as a limit, the gas of an already signed transaction changes at
  the fork; a transaction that declares one dependency 17 times or more would pay more after it.
- Alternative 2: the builder strips the proof out of the transaction, so its encoding in the block
  and therefore its hash differ from the pool's (`0x47ef604a...0367` in the pool,
  `0xada972c9...2cc5` in the block, in the implementer's test). The signature hash is the same.
  The hash returned at submission names nothing on chain, and a stripped transaction cannot return
  to the pool after a reorganization, because its signature is no longer in it.
- Alternative 4: `tx_hash` is asserted equal in the pool and in the block; the header, the Engine
  API field, storage, peer-to-peer messages and the pooled form are unchanged.
- Blocks of a few transactions get larger at milestone 2 on every alternative: a proof is about
  200,000 bytes whatever it covers. One transaction: 8,605 bytes at Hegotá against about 203,000
  at IStar (Alternatives 2 and 4, implementers' tests). The lifecycle tables in `RESULTS.md` give
  the sizes at every block size.

What milestone 2 rejects, tested on every branch (block invalid on each import path, and `INVALID`
through the Engine API where the branch has a field for it): a proof that covers one claim fewer
than the block declares; a proof made for a substituted claim (another message; another key); a
proof that covers one claim more; a flipped byte; a truncated proof; an empty proof with
leanSPHINCS claims present; a non-empty proof with none; a wrong header commitment; a proof over
1 MiB; the previous fork's form in an IStar block and the IStar form in a Hegotá block. The
standalone prover benchmark also checks, for every proof it makes, that verification fails for a
substituted claim and with a claim missing.

Pre-IStar behaviour is unchanged by the milestone-2 code: see section 5.

## 5. Execution-spec regression runs

The 18,808 blockchain fixture files of ethrex's runner, per tree (`data/ef/`, table in
`RESULTS.md`). The baseline passes all of them.

- Every fixture of every fork before Hegotá passes on the eight trees (15,336 files).
- Hegotá fixtures (`for_bogota`, and the Amsterdam-to-Bogotá transition files) were generated
  without any of the proposals, so they fail exactly where a proposal changes the format:
  - Alternatives 1, 3 and 4: all 3,428 Hegotá files and 35 of the 44 transition files fail, at the
    genesis header (the proposal adds a header field) or at the first post-fork header.
  - Alternative 2: 2,328 of 3,428 Hegotá files and 36 of the 44 transition files pass. The 1,108
    files that fail (1,100 and 8) are 1,067 on the transactions root (the frame transaction's
    encoding differs), 38 that expect another rejection reason for an invalid frame transaction,
    and 3 whose error is a difference in gas used (`precompile_warming`,
    `precomps_eip2929_cancun`, `failed_tx_xcf416c53_paris`). Three more files counted under the
    transactions root also hold such cases, 34 cases in 6 files in all: 15 use less gas than the
    fixture expects and 19 use more, 18 of them about 2 million more. Every case that names an
    address names `0x12`, `0x13` or `0x14`, where the implementation places its verifier
    precompiles; a precompile's address is warm, and a failed call to one consumes the gas
    forwarded to it. The cases were not traced one by one.
- No failure was found outside what its proposal changes, with that caveat for the gas cases.
- Each milestone-2 tree fails exactly the files its milestone-1 tree fails (same set), so the
  aggregation code changes nothing before IStar.

Consequence: Alternatives 1, 3 and 4 cannot run any existing Hegotá fixture, so their evidence of
no regression at Hegotá is their own test suites; Alternative 2 keeps direct evidence from the
2,328 files that still pass.

## 6. Consensus client

Variants of the consensus client (ethlambda) for every case that needs one, implemented and
unit-tested (workspace tests, lint and the consensus spec tests pass on each); none was run
against its execution-client variant on a network. Details and line counts in
`notes/consensus-client-variants.md`.

| Case | Consensus-side change |
|---|---|
| Alternatives 1 and 3, milestone 1 | the payload carries the witness list; one fork epoch |
| Alternative 2, milestone 1 | none |
| Alternative 4, milestone 1 | one opaque byte list in the payload; one fork epoch |
| Alternatives 1 and 3, milestone 2 | the proof replaces the witness list; a second fork epoch |
| Alternative 2, milestone 2 | first change: one opaque byte list from the second fork epoch |
| Alternative 4, milestone 2 | none |

## 7. Not tested

- No multi-node network, no consensus client driving the execution client: peer-to-peer paths are
  tested at the message and handler level.
- No execution-spec or hive fixtures exist for any of the proposals' blocks.
- The stateless guest was not built; on every branch it refuses blocks whose leanSPHINCS
  signatures it cannot verify.
- Nothing was run on mainnet-like state: every chain starts from a genesis that holds the accounts
  of the workload.
