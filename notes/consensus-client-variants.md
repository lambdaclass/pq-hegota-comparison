# Consensus-client variants (ethlambda)

Report of their implementer, 2026-11-26. All local, signed, not pushed; none was run
against its ethrex variant on a network ("implemented and unit-tested"). Worktrees:
`~/Repositories/lambdaclass/ethlambda-wt/<branch>`. Base for every number: `30ad953c`, the
merge-base of `pq-el-devnet-0` and `origin/main`. `pq-el-devnet-0` also carries two commits that are
not the feature (genesis anchor fix `65e37167`, payload build window `2debc1bf`: 2 files, +80 -7);
"vs base" leaves them out.

| Case | Branch @ commit | vs base (feature alone) | vs `pq-el-devnet-0` | `make test` |
|---|---|---|---|---|
| A1 M1 | `pq-el-devnet-0` @ `7aef8bd7` | 28 files, +1317 -34 | n/a | not re-run |
| A3 M1 | same as A1 M1 | same | 0 | same |
| A2 M1 | none needed | 0 | n/a | n/a |
| A4 M1 | `pqx-cl-a4-m1` @ `44ecfb32` | 28 files, +1285 -35 | 28 files, +362 -395 | 4011 passed, 0 failed |
| A1 M2 (slot kept) | `c76796a4` (to be renamed `pqx-cl-a1-m2-append`) | 28 files, +2170 -35 | 26 files, +1025 -173 | 4024 passed, 0 failed |
| A3 M2 | same as A1 M2 | same | same | same |
| A4 M2 | none needed beyond A4 M1 | 0 more | 0 more | n/a |
| A2 M2 | `pqx-cl-a2-m2` @ `be5ff387` | 26 files, +1279 -29 | not based on it | 4010 passed, 0 failed |

| Diff | Production | Tests | Docs |
|---|---|---|---|
| A1 M1, vs base | 13 files, +523 -26 | 21 files, +698 -6 | 2 files, +96 -2 |
| A4 M1, vs base | 13 files, +493 -27 | 21 files, +688 -6 | 2 files, +104 -2 |
| A4 M1, vs `pq-el-devnet-0` | +135 -166 | +168 -178 | +59 -51 |
| A1 M2 (slot kept), vs base | 13 files, +772 -27 | 21 files, +1241 -6 | 2 files, +157 -2 |
| A1 M2 (slot kept), vs `pq-el-devnet-0` | +377 -129 | +580 -37 | +68 -7 |
| A2 M2, vs base | 13 files, +490 -25 | 19 files, +687 -2 | 2 files, +102 -2 |

- About a third of the added production lines are comments or blank (179 of 523 for A1 M1, 176 of
  493 for A4 M1, 296 of 772 for A1 M2, 176 of 490 for A2 M2). Nothing generated in any of them.
- Raw diffs against `30ad953c`, enabler commits included: A1 M1 +1397 -41, A4 M1 +1365 -42,
  A1 M2 +2250 -42.
- A test line is one inside a `#[cfg(test)]` module, in a `tests/` directory or in a `*_tests.rs` file.
- On each of the three branches, exit 0: `make lint`; `make test` (release-fast, 94 ignored as
  before); `make test-beacon` (consensus-spec-tests v1.7.0-beta.2: 7493 mainnet and 49577 minimal
  cases, 0 failed); `mdbook build` with the link checker.

## What the consensus client has to know

- **A1 M1 / A3 M1 (witness list):** does not parse the list but checks each item's length (7,740
  bytes) on gossip. One epoch (`HEZE_FORK_EPOCH`). Wire limits unchanged; the list has no bound of
  its own, only the 10 MiB envelope cap (about 1,350 witnesses).
- **A2 M1:** nothing: no field, no epoch, no rule.
- **A4 M1 (`claim_witnesses`):** one opaque `ByteList[2,097,152]`, never parsed, so no per-item
  gossip rule. The same one epoch. The bound is the container type's, so an oversized payload
  fails to decode; wire limits unchanged.
- **A1 M2 / A3 M2 (`dependency_proof`):** one opaque `ByteList[1,048,576]`, never parsed. A second
  epoch. `dependencyProof` replaces `dependencyWitnesses` on the Engine API; wire limits unchanged.
- **A4 M2:** nothing: the version byte is never read on this side (a test feeds unknown version
  bytes through the gossip rule); no second epoch, no code.
- **A2 M2 (`aggregate_proof`):** the first consensus change for Alternative 2. One opaque
  `ByteList[1,048,576]`, `aggregateProof` on the Engine API, from the later epoch only.

## Choices and assumptions

- The later epoch: ethlambda has no beacon fork after heze, so the M2 branches read one more config
  key, `LSTAR_FORK_EPOCH`, the way `HEZE_FORK_EPOCH` is read (default never). `Config` is stored as
  SSZ, so a data directory written without the key does not open.
- A1 M2 as first implemented keeps the witness list's SSZ slot, always empty (21 fields, 4 bytes
  per payload, a departure from EIP-8288). The faithful variant (deactivate the list per EIP-7495,
  decode every envelope with the config and the payload's slot) was first only estimated: about
  +300 -80 on top and about 8 more files. It is now being implemented as the main variant; the
  slot-kept one stays as a labelled secondary data point.
- Consensus payload header for EIP-8288: nothing. Gloas has no `ExecutionPayloadHeader`; a block
  commits to its payload through the bid's `block_hash`, and the execution client recomputes
  `dependency_proof_hash` and `block_deps_hash`.
- A2 M2 starts from `30ad953c`, so on a Gloas-at-genesis devnet it would need the two enabler
  commits cherry-picked.
- Unrelated, left alone: on `pq-el-devnet-0` an error string in `stf/gloas.rs` has a run of spaces
  from a broken line continuation ("is present          exactly from HEZE_FORK_EPOCH").

## A1 M2 / A3 M2, final: the EIP-8288 container (replaces the "slot kept" row above)

The faithful variant is the main one, on `pqx-cl-a1-m2`, in two signed commits; the slot-kept
variant is the labelled secondary data point on `pqx-cl-a1-m2-append`. Nothing pushed.

| What | Branch @ commit | Diff | `make test` |
|---|---|---|---|
| Decoding by epoch, no container change | `pqx-cl-a1-m2` @ `a09a4b6f` | 23 files, +657 -140 | 4011 passed, 0 failed |
| Field change (list inactive, proof appended) | `pqx-cl-a1-m2` @ `ff97b3fc` | 27 files, +1015 -187 | 4027 passed, 0 failed |
| Both, vs `pq-el-devnet-0` | same | 40 files, +1641 -296 | same |
| Both, vs base (feature alone) | same | 42 files, +2759 -131 | same |
| Append variant, vs `pq-el-devnet-0` | `pqx-cl-a1-m2-append` @ `2f5c789b` | 26 files, +1032 -173 | 4024 passed, 0 failed |

| Diff | Production | Tests | Docs |
|---|---|---|---|
| Decoding commit | 17 files, +405 -88 | 12 files, +241 -52 | +11 |
| Field-change commit | 14 files, +351 -140 | 20 files, +596 -37 | +68 -10 |
| Append variant | 13 files, +379 -129 | 19 files, +580 -37 | +73 -7 |

- `make lint` and `make test-beacon` exit 0 after each of the two commits; the spec fixtures go
  through the hand-written envelope decoders. The hand-written root of the deactivated field is
  tested against libssz's derive with `active_fields = [1 x 19, 0, 1]`.
- Raw diff of `pqx-cl-a1-m2` against `30ad953c`, enabler commits included: +2839 -138.
- Comments or blank lines among added production lines: 122 of 405, 178 of 351, 188 of 379.

Findings:

- Replacing a field costs the same as appending one once decoding is by epoch: the field-change
  commit (+1015 -187) is the size of the append variant (+1032 -173).
- The decoding commit (+657 -140 over 23 files; no container, encoding or root changes) is the
  whole price of ethlambda having no fork machinery. It is a property of the client, not of a
  proposal.
- The ambiguity is real: a payload with an empty witness list and one with an empty proof encode to
  the same bytes and hash to different roots (a test pins it).
- A2 M2 escapes fork-aware decoding in ethlambda only because an appended field lengthens the fixed
  part, which is the same byte-sniffing shortcut. A client with fork machinery decodes every
  changed container as its fork's type, appended, replaced or removed alike. So the decoding work
  is charged to no alternative, or equally to every one that changes the payload: A1, A3 and A4 at
  M1; A1, A3 and A2 at M2. Only A2 M1 and A4 M2 need no consensus change either way.
- Generic decoding touched: the payload, the envelope, the signed envelope, the engine's
  `NewPayloadRequest`, three Beacon API wrappers; decode sites in gossip, envelope req/resp,
  storage (two reads), checkpoint sync and both forms of the envelope publish endpoint; the
  validator client, which reads the epochs from the node's `config/spec`; three spec-test runners.
- Implementation notes: decoding reads `slot_number` from inside the payload bytes to choose the
  container; the hand-written decoders copy the payload bytes once per nesting level; a payload
  with both a witness list and a proof can exist in memory (JSON can say it), every rule rejects it.
- How to compare (the implementer's recommendation, adopted): report the decoding commit (+657 -140) as
  this client's missing fork machinery and charge it to no alternative; compare the field changes:
  A1 M2 at +1015 -187 against A2 M2 at +1279 -29 from the base (A2 M2 also builds the
  optional-field codec that A1 already has from M1, which is why it is the larger). Per upgrade the
  cost is the same; what differs is how many payload upgrades each alternative pays for: A1 and A3
  at both milestones, A2 only at M2, A4 only at M1.
- `pqx-cl-a1-m2-append` head is `2f5c789b` (`c76796a4` plus a comments-and-docs commit that labels
  the departure from EIP-8288); its worktree has no build output.

## Rename of the later epoch: IStar (2026-11-26)

The fork at which the aggregate proof arrives is IStar, the fork right after Heze, not LStar. One
signed local commit per branch renames the config key to `ISTAR_FORK_EPOCH` (field
`istar_fork_epoch`) and every text about that epoch. Pure rename, checked line by line; diff sizes
and test counts are unchanged.

| Branch | New head | Rename commit | `make test` |
|---|---|---|---|
| `pqx-cl-a1-m2` | `94311244` | 11 files, +51 -51 | 4027 passed, 0 failed |
| `pqx-cl-a1-m2-append` | `70d6159c` | 10 files, +43 -43 | 4024 passed, 0 failed |
| `pqx-cl-a2-m2` | `9d66ae10` | 10 files, +50 -50 | 4010 passed, 0 failed |

`make lint` exits 0 on the three; `make test-beacon` on `pqx-cl-a1-m2` passes (7493 mainnet and
49577 minimal cases). Earlier commit messages on these branches still name `LSTAR_FORK_EPOCH`
(commits are not amended). Wherever this file says `LSTAR_FORK_EPOCH` above, read
`ISTAR_FORK_EPOCH`. Final branch names in ethlambda are the same as in ethrex
(`eip-8504-proof-frames`, `eip-8141-proof-frames`, `eip-8141-leansphincs-signature-list`,
`eip-8141-segregated-claims`), built at the end.
