# Native leanSPHINCS signatures on EIP-8141 frame transactions: four proposals implemented and measured on one client

## Summary

1. Four proposals that give Ethereum's execution layer native post-quantum (leanSPHINCS) signatures on top of EIP-8141 frame transactions were implemented on the ethrex execution client, each on a branch of the same baseline commit.
2. Each proposal was implemented at two milestones. At milestone 1 every node verifies every signature individually. At milestone 2 the block builder replaces the signatures of a block with one aggregate proof.
3. Each implementation was tested before it was measured: with its own test suite, with twelve checks that are the same on every branch (the transaction lifecycle, the migration of an existing account and ten rejections), and with the execution-spec fixtures that the client has a runner for.
4. One harness then drove the same transaction lifecycle on every branch, from submission to block import, and recorded sizes, gas, the capacity of a block at a gas limit of 200,000,000, and times. A separate benchmark measured the aggregation prover alone.
5. The report also counts the lines that each implementation changes, per component, tests the transition from milestone 1 to milestone 2 on one account, and reads the four texts against leanPCS, mempool aggregation and EIP-8288.

## Disclosure, scope and conventions

**Disclosure.** Alternative 1 (EIP-8504) is the proposal of the authors of this report. The other three are not. The report does not argue for any of the four. Where a result goes against Alternative 1, the report states it in the section that it belongs to and again in the list of findings (section G), in the same form as the results that go against the other alternatives.

**Starting preference.** The authors began this work with a preference for segregated witnesses, that is, for designs that carry the signature beside the transaction, as Alternatives 1, 3 and 4 do and Alternative 2 does not. Several results go against that preference, most of them at milestone 1. Section G lists them together, next to the results that go for it, and separates what follows from a proposal from what is a decision of these implementations.

**Scope.** The experiment is bounded as follows.

- It uses one execution client (ethrex) at one baseline commit, and one consensus client (ethlambda) for the consensus-layer side of each change. The consensus-layer changes were implemented and unit-tested, and they were not run on a network.
- Every time was measured on one machine (section H).
- Each proposal runs with its own provisional values, that is, its gas constants and its limits. Nothing is tuned and nothing is normalized across the alternatives. Every result about gas or capacity holds for those values, and tuning them is a different experiment.
- Milestone 2 is aggregation by the block builder alone. The experiment implements neither mempool aggregation nor leanPCS; section F reads the texts against both.

**Fork names.** Milestone 1 activates at Hegotá. Milestone 2 activates at the fork after Hegotá, which this report calls IStar. The client's list of forks goes from Hegotá to a later fork, LStar, which has content of its own (EIP-8079), so each branch adds IStar between the two in a commit that changes no behaviour. Section D reports that commit apart from the proposals.

**Terms.** The baseline is the unmodified client at the baseline commit, on which an account without code sends an EIP-8141 frame transaction that one secp256k1 signature authorizes. A term that a specification defines (dependency, witness, claim, proof frame, verifier, wrapper) has, in each sentence, the meaning of the specification that the sentence is about. "Signature" means the 7,740-byte leanSPHINCS signature, whatever a text calls it: it is a witness in Alternatives 1 and 4 and a proof in Alternative 2. "Aggregate proof" means the one proof that a block of milestone 2 carries.

**Labels.** Each result says how it was obtained.

- **Measured** means measured by the lifecycle harness (sections B and C), by the standalone benchmark of the prover (section C), by a test (the sentence says so), or by the line counter (section D).
- **Computed** means obtained by arithmetic from the constants of the specifications or from measured values; the sentence says from which.
- **Estimated** means extrapolated from a measurement, and not measured.
- **Specification** means that a text states it, and **left open** means that the text does not determine it.

**Sections.** A compares the four specifications. B and C give the results of milestone 1 and of milestone 2. D counts the code. E follows a deployment from milestone 1 to milestone 2. F reads the texts against later items of the roadmap. G lists the findings, sets them against the authors' starting preference, separates the properties of the proposals from the decisions of the implementations, and lists the limitations and the open points. H says how to reproduce every number.

## A. Specification comparison

### Sources

| Label | Document | Where it lives | Revision used | Cited as |
|---|---|---|---|---|
| Alternative 1 | EIP-8504, "Proof frames for leanSPHINCS signatures" | `ethereum/EIPs`, pull request 12672 | head `96da3c17047ad31608c40bfe75049db78dc4417d` | `alt1-eip-8504.md` |
| Alternative 2 | "Update EIP-8141: Add PROOF frame mode", a rewrite of EIP-8141, "Frame Transaction" | `ethereum/EIPs`, pull request 12714 | head `9c7074e01b8698e057aa46363761a902f4e3edd8` | `alt2-eip-8141.md` |
| Alternative 3 | "Signature list, not proof frames: how 8141 can carry leanSPHINCS, leanPCS and ML-DSA", a design note | HackMD | downloaded 2026-11-26, SHA-256 `b51cc9af7446ac7b17a121fd04c97945d1d424321a6a6c858c2ef47636683728` | `alt3-signature-list.md` |
| Alternative 4 | "Declarative claims, segregated witnesses, and HASCLAIM", a rewrite of EIP-8141, "Frame Transaction" | `kevaundray/EIPs`, pull request 7 | head `787a376141d35b76649be724df8ee629918651c7` | `alt4-eip-8141.md` |
| EIP-8288 | "In-mempool signature and proof aggregation" | `ethereum/EIPs`, branch `master` | `ade9e9cab7e148bba4cd293f916a4a189cd7a8aa` | `eip-8288.md` |
| leanPCS draft | "leanPCS" | `leanEthereum/leanPCS` | `38432076ad4b8154f427f4e0eb851e8f799d8dc3` | `leanpcs-draft.md` |

A citation has the form `file.md:LINE`. The files are under `specs/`, and their line numbers are those of the revisions above. The note of Alternative 3 states no licence, so the repository does not redistribute its text: `specs/README.md` gives its address and the SHA-256 above. `eip-8141.md` stands for EIP-8141 at the EIP-8288 revision, the text that Alternatives 1 and 3 extend; pull request 12672 does not change it.

### The four alternatives

**Alternative 1** adds one frame mode to EIP-8141, the proof frame, and keeps EIP-8141's signature list. A proof frame executes no code. Its `data` is a list of 96-byte triples `(scheme, data_hash, verification_key_hash)`, the transaction's dependencies. The only scheme is leanSPHINCS: a dependency states that the message `data_hash` is signed under the public key `verification_key_hash`, and a zero `data_hash` stands for the transaction's signature hash. The signatures are witnesses, outside the transaction: a wrapper carries one per dependency in the mempool, and the block body carries one per distinct dependency, under a new header commitment. Every node verifies them outside the EVM, and accounts read the triples with the existing frame introspection instructions.

**Alternative 2** rewrites EIP-8141: it removes the signature list and adds the `PROOF` frame mode. A proof frame asserts a claim `(verifier, key, msg)`: the verifier, which is the frame's resolved target, attests that `key` authorizes `msg`, and a zero `msg` stands for the canonical signature hash. The frame's `data` is `key || msg || proof`, so the proof, here a leanSPHINCS signature, travels inside the transaction. The frame calls its verifier, a new verifier precompile or any contract, in a pure context, and a claim that does not hold makes the transaction invalid. The canonical signature hash replaces each proof by its length, and code reads claims with the new `PROOFPARAM` instruction. The block, the Engine API and the consensus layer do not change.

**Alternative 3** is a design note, not a specification. It declares dependencies in EIP-8141's signature list instead of in EIP-8288's frame mode. A leanSPHINCS entry is `[LEANSPHINCS, pk, "", ""]`: its `signer` is the 32-byte public key, and its `signature` is empty from the start. The signature "only ever travels in the 8288 wrapper", and mempool nodes and builders fold it into EIP-8288's recursive STARK. The note leaves the wrapper, the gas and a signer parameter to EIP-8288 and leanPCS. It describes only the aggregated design, so the experiment implemented its milestone 1 with Alternative 1's wrapper, block witness list and witness charge.

**Alternative 4** rewrites EIP-8141: it removes the signature list and adds a list `claims` to the transaction body, `tx_body`. An entry `[verifier, key, msg, gas_limit, witness_len]` asserts a claim `(verifier, resolved_key, resolved_msg)`. The witness, the raw bytes that satisfy a claim, is outside `tx_body`: it travels in the pooled form of the transaction and in the block's `claim_witnesses`, a versioned byte string under a new header commitment, with one witness per dependency of the block. The protocol verifiers are reserved addresses that nodes evaluate natively, not precompiles; any other verifier is a contract that runs in a pure context. A node verifies a block's dependencies before it executes any transaction, and frames test for a verified claim with the new `HASCLAIM` instruction.

### Comparison

| | Alternative 1 | Alternative 2 | Alternative 3 | Alternative 4 |
|---|---|---|---|---|
| Where a signature is declared | A proof frame, mode `PROOF_FRAME_MODE` (`4`) | A proof frame, mode `PROOF` (`4`), before all other frames | An entry of EIP-8141's `signatures` list, scheme `LEANSPHINCS` | An entry of `claims`, a list in `tx_body` |
| What the declaration contains | 96-byte triples `(scheme, data_hash, verification_key_hash)`; `LEANSPHINCS_SCHEME` is `0x10` | The claim `(verifier, key, msg)`: `target`, then `key` and `msg` in `data` | `[LEANSPHINCS, pk, "", ""]`: scheme, 32-byte key, `msg`, empty `signature` | `[verifier, key, msg, gas_limit, witness_len]`; the last two are `0` for leanSPHINCS |
| Where the signature bytes are | Outside the transaction: wrapper `witnesses` in the mempool, `dependency_witnesses` in the block body | Inside the transaction, in `data` after the claim, in mempool and block alike | Never in the transaction: "the 8288 wrapper" in the mempool; the block has the recursive STARK only | Outside `tx_body`: `witnesses` of the pooled form, `claim_witnesses` in the block |
| Who verifies, and when | Mempool node at admission, before simulation; every node at block import, outside execution | Mempool node before reading state; every node when the proof frame executes | Mempool nodes and builders, by aggregating; nodes verify the block's proof | Mempool node before reading state; every node before the block's transactions execute |
| What validation code reads, and how | The frame's mode, data length and triples, with `FRAMEPARAM` and `FRAMEDATACOPY` | The claim, with `PROOFPARAM`; proof bytes only if the frame sets `PROOF_READ_FLAG` | The entry's scheme, signer and `msg`; the signer parameter is not defined | Whether a verified claim exists, with `HASCLAIM(verifier, key, msg)` |
| What the transaction hash covers | The EIP-8141 payload, proof frame included; no witness | The payload, proof bytes included; the text defines no function | The text does not say | `tx_body`: `keccak(FRAME_TX_TYPE + rlp(tx_body))`; no witness |
| What the signing hash covers | EIP-8141's `compute_sig_hash`; the frame's `data` as encoded | The payload, each proof replaced by its length, plus its digest if committed | EIP-8141's `compute_sig_hash`, unchanged | `tx_body` under a domain byte: `keccak(FRAME_TX_TYPE + 0x00 + rlp(tx_body))` |
| New or changed opcodes and precompiles | None | `PROOFPARAM` (`0xb4`); `TXPARAM` `0x0B`; three verifier precompiles; no signature list | No new opcode; changes asked of `SIGPARAM`, `SIGDATACOPY` and `ARBITRARY` | `HASCLAIM` (`0xb4`); no precompile; no signature list |
| Gas for one leanSPHINCS signature | `LEANSPHINCS_VERIFICATION_GAS` `3000` + `LEANSPHINCS_WITNESS_GAS` `495360`; about 5 × 10^5; a dedicated witness charge | Verifier `13200`; proof bytes at 16 gas (intrinsic) or 64 gas (floor); about 5 × 10^5; the calldata floor | The text does not say | `LEANSPHINCS_VERIFICATION_GAS` `13200` + `WITNESS_BYTE_GAS` `4` × `7740`; about 4.4 × 10^4; a per-byte witness price |
| Limits on signatures per transaction | `MAX_SIGS_PER_TX` `16` (mempool policy); 33 by `TX_MAX_GAS_LIMIT` (consensus) | `MAX_FRAMES` `64` (consensus); 7 by `MAX_VERIFY_GAS` (mempool policy) | The text does not say | `MAX_CLAIMS` `64` (consensus); 7 by `MAX_VERIFY_GAS` (mempool policy) |
| Limits on signatures per block | The block gas limit and the EIP-7934 block size (consensus) | The block gas limit (consensus); no limit of its own | The text does not say | `MAX_BLOCK_WITNESS_BYTES` `2097152` (consensus): a bound in bytes |
| Block and header changes | Body list `dependency_witnesses`; header `dependency_witnesses_hash` | None | EIP-8288's: "the single STARK in the header" | Byte string `claim_witnesses`; header `claim_witnesses_hash` |
| Engine API change | `dependencyWitnesses` in the payload and in the payload bodies | None | The text does not say | `claim_witnesses` through `engine_newPayload` and `engine_getPayload`; no field name |
| Consensus-layer change | `dependency_witnesses`, a list of opaque byte lists, on `ExecutionPayload` | None | The text does not say | One opaque `ByteList` on `ExecutionPayload`, bounded by `MAX_BLOCK_WITNESS_BYTES` |
| Peer-to-peer change | Wrappers announced by hash and sent on request; `eth` messages not defined | None | "the 8288 wrapper"; the text does not say more | Pooled form with `witnesses` over the existing messages; block bodies carry `claim_witnesses` |
| Mempool rules specific to the proposal | One transaction per wrapper, `mode` `0`; proof frames exempt from `MAX_VERIFY_GAS` | Proof frames precede any recognized prefix and count against `MAX_VERIFY_GAS` | Validation runs in `VERIFY` frames "within `MAX_VERIFY_GAS`" | `wrapper_version` `0`; one witness per claim; claims count against `MAX_VERIFY_GAS` |
| What the text says about aggregation | A later upgrade can replace the witnesses with one proof, as EIP-8288 does | A later EIP can strip proofs that are not readable; no encoding, no block field | It is the only design described, on EIP-8288's wrapper and proof | A later version byte of `claim_witnesses` can carry one recursive STARK; no encoding |

**Gas.** In Alternative 1, `3000` is the proof frame's `limits.execution` per declared triple, and `495360` (`LEANSPHINCS_SIGNATURE_SIZE` × 4 × `TOTAL_COST_FLOOR_PER_TOKEN`) is added per distinct dependency to both `frame_tx_intrinsic_gas` and `calldata_floor_gas`. In Alternative 2, the frame's `limits.execution` is charged in full and has to cover `13200` plus the verifier's warm access (100); each proof byte costs 4 × `STANDARD_TOKEN_COST` in the intrinsic gas (123,840 in total) and 4 × `TOTAL_COST_FLOOR_PER_TOKEN` in the calldata floor (495,360), and the floor is the larger side unless the other frames' execution limits exceed roughly 360,000 gas (derived). In Alternative 4, `13200 + 4 × 7740 = 44160` enters both sides, and the witness bytes stay out of `calldata_floor_tokens`. In all three the declaration also pays calldata costs, and a proof frame pays `FRAME_TX_PER_FRAME_COST` (`475`).

**Limits.** In Alternative 1 the figure of 33 and a bound of 1,083 witnesses per block under EIP-7934 are the text's own. Both figures of 7 are derived from `MAX_VERIFY_GAS = 100_000`. In Alternative 2 the calldata floor under `TX_MAX_GAS_LIMIT` allows at most 33 leanSPHINCS proof frames per transaction (derived), and the text does not mention EIP-7934. In Alternative 4 the bound in bytes allows at most 270 leanSPHINCS witnesses per block (derived). No text gives the block builder a verification rule of its own.

**Values that differ.** `LEANSPHINCS_VERIFICATION_GAS` is `3000` in Alternative 1, as in EIP-8288, and `13200` in Alternative 4, which is also the cost of Alternative 2's precompile. Alternative 1 pins leanSPHINCS to EthLib commit `c4474ed422d83b6b735ef802ee43960abe1b788f`, and Alternatives 2 and 4 pin it to `f0e41b61ed6349f7ae35e8a4528c7da847bf27a8`; all three give a 7,740-byte signature. secp256k1 and P-256 verification cost `3000` and `6900` in Alternative 2, and `2800` and `6700` in Alternative 4. Alternative 1 marks every value it defines, except the mode and the scheme identifier, as provisional; Alternative 4 does so for `MAX_BLOCK_WITNESS_BYTES` and `WITNESS_BYTE_GAS`.

### Differences that matter for the measurements

1. Alternative 2 is the only one that puts the signature inside the transaction, so its transaction size and its transaction hash include the signature.
2. Alternatives 1 and 4 change the block, the header, the Engine API and the consensus layer at milestone 1, whereas Alternative 2 changes none of them.
3. Alternative 4 is the only one that bounds a block's signatures in bytes (at most 270 leanSPHINCS witnesses), whereas Alternatives 1 and 2 bound them by gas.
4. One signature costs about eleven times less gas in Alternative 4 (4 gas per signature byte) than in Alternative 1 (64 gas per byte) or in Alternative 2 when the calldata floor binds (64 gas per byte), so every capacity result follows from these provisional values.
5. A block of Alternative 1 or 4 carries one signature per distinct dependency, shared by the transactions that declare it, whereas a block of Alternative 2 carries one proof per proof frame.
6. Alternatives 1 and 4 verify signatures outside frame execution, whereas Alternative 2 verifies each one as the execution of a proof frame.
7. The public mempool admits at most 16 leanSPHINCS signatures per transaction in Alternative 1 and at most seven in Alternatives 2 and 4.
8. Alternative 3 defines no stage without aggregation, so in the experiment its milestone 1 differs from Alternative 1's only in where the declaration is.

## B. Milestone 1: native leanSPHINCS without aggregation

### What was implemented

The four implementations start from the same commit of the client and call the same function for native leanSPHINCS verification, which comes from the leanVM library at the revision that section H gives.

- **Alternative 1.** The implementation has the proof frame, the wrapper that carries one witness per dependency at submission and in the mempool, the block body list `dependency_witnesses` under the header field `dependency_witnesses_hash`, the Engine API field `dependencyWitnesses`, and a check, before a block executes, that each witness satisfies its dependency. The text defines no peer-to-peer messages for wrappers, so the implementation adds a provisional protocol version, `eth/73`, which announces wrappers by hash and serves them on request.
- **Alternative 2.** The implementation has the `PROOF` frame mode with the signature inside the transaction, the three verifier precompiles and `PROOFPARAM`, and it removes EIP-8141's signature list. The text leaves the addresses of the precompiles to be determined, and the implementation uses `0x12`, `0x13` and `0x14`. Nothing changes in the block, the Engine API, the peer-to-peer protocol or the consensus layer.
- **Alternative 3.** The note defines no stage without aggregation. Its milestone 1 is the implementation of Alternative 1 plus one commit, which moves the declaration from a proof frame to a `LEANSPHINCS` entry of the signature list. The wrapper, the block's witness list, the header field, `eth/73` and the witness charge (`LEANSPHINCS_WITNESS_GAS`, 495,360 gas per distinct dependency) are those of Alternative 1.
- **Alternative 4.** The implementation has the list `claims` in `tx_body`, the pooled form that carries one witness per claim over the existing transaction messages, the block's `claim_witnesses` under the header field `claim_witnesses_hash`, the Engine API field `claimWitnesses` (the text names no key), `HASCLAIM`, and the protocol verifiers at reserved addresses, which the text leaves to be determined and the implementation places after `ENTRY_POINT`. A node verifies every dependency of a block before the block executes. The branch started from the branch of Alternative 1 and replaced `eth/73` and the wrapper with the pooled form.

Where each implementation verifies a signature is a property of the implementation, and several numbers below depend on it. The harness records it with every run.

| Stage | Baseline (secp256k1) | Alternatives 1 and 3 | Alternative 2 | Alternative 4 |
|---|---|---|---|---|
| Pool admission | once, on the calling thread | once, on the calling thread | once, on the calling thread | once, on the calling thread |
| Block construction | again, while the builder executes | not verified again | again, while the builder executes | not verified again |
| Import, sequential path | while each transaction executes | one loop before execution | while each transaction executes | one loop before execution |
| Import, pipeline | while each transaction executes, on the thread pool | one loop before execution, on one thread | while each transaction executes, on the thread pool | one loop before execution, on one thread |

The table shows two groups. The baseline and Alternative 2 verify a signature as part of the execution of its transaction, so the builder verifies it again and the pipeline verifies on every thread. Alternatives 1, 3 and 4 verify a block's signatures in one loop, on one thread, before the block executes, and their builders take what the pool verified. The last row is an asymmetry of the implementations and not of the proposals: no text requires a node to verify a block's signatures on one thread.

### Correctness

Each implementation was tested in three ways before it was measured: with its own suite, with twelve checks that are common to every branch, and with the execution-spec fixtures.

**Each implementation's own suite.** The client's workspace test suite passes on the final tree of every branch, which holds both milestones: 2,647 tests pass for Alternative 1, 2,620 for Alternative 2, 2,649 for Alternative 3 and 2,654 for Alternative 4, and none fails (measured by test). Thirteen tests are ignored on each branch; where the implementation notes list them, they are one manual latency test, the two measurements of the harness and ten documentation tests. The format check and the two lint configurations of the client pass on the four.

The suites did not cover the same rejections before the common checks were written. Alternatives 1 and 3 had pool tests for a signature of another key, for a missing signature and for a mismatch, and block tests for a flipped bit and for a missing witness list. Alternative 2 had no test that rejects a block at import for any of the five faults listed below. The notes record nothing comparable for Alternative 4. The common checks remove these differences, because every branch runs the same ten rejections.

**The twelve common checks.** The harness has twelve checks, in a file that is byte-identical on every branch.

- One check takes two transactions of every workload through the whole lifecycle: submission, pool admission, block construction, and import on both import paths.
- One check migrates an existing account and sends a transaction that its new key authorizes (described below).
- Ten checks require that a signature that does not authorize a transaction is refused: five faults, each at pool admission and at block import.

The twelve pass on the nine measured trees, that is, the baseline and the four alternatives at both milestones, on the measurement machine, before each measurement (measured by test). On the baseline the migration does not apply, and the workload with two signatures is recorded as not supported.

| Fault | Alternatives 1 and 3 | Alternative 2 | Alternative 4 |
|---|---|---|---|
| Invalid signature | one bit of the witness flipped | one bit of the proof flipped | one bit of the witness flipped |
| Signature of another key | witness signed with another key | proof signed with another key | witness signed with another key |
| Malformed or truncated signature | witness one byte short, one byte long, empty | proof one byte short, one byte long | witness one byte short, one byte long, empty |
| Missing signature | no wrapper; empty witness list | proof frame without a proof; no proof frame | no witnesses; empty `claim_witnesses` |
| Declaration and signature do not match | witness count differs; header commits to another list | claim of another message; verifier of another scheme | witness count differs; header commits to other bytes |

The table gives the main variants of each fault at milestone 1; each adapter of the harness lists all of them, and each variant is matched against the text of an error.

- Every variant is refused at pool admission, where it applies, and at block import, and no alternative records a fault as impossible to express at either layer.
- One variant behaves differently on the two import paths. A block of Alternative 1 or 3 whose header commits to another witness list is refused by the pipeline and imported by the sequential path, because the sequential path of the client does not compare a body with its header, on the baseline either. The check runs that variant on the pipeline only.
- Alternative 4 compares the commitment inside its check of the witnesses, so both paths refuse a wrong commitment.
- The fifth fault does not mean the same thing in every alternative, because each proposal binds a declaration to its signature in its own way.

**Migration of an existing account.** One path migrates an account that a secp256k1 key controls, in the four alternatives. The account sends one EIP-7702 transaction to itself, with an authorization of its own and with its new 32-byte public key as data. The delegate requires that the caller is the account itself, stores the key in storage slot 0, and adopts the validation code with `SETCODEFROM` (EIP-8298). The check then asserts the account's code hash, the stored key and the nonce. It asserts that a transaction signed by the old key is refused (EIP-3607), that a transaction authorized by another key of the new scheme is refused, that a transaction authorized by the new key is included, and that both blocks import on a fresh node on both paths.

- The migration uses 133,110 gas in each of the four alternatives (measured by test).
- The first transaction that the new key authorizes uses 523,904 gas in Alternative 1, 519,009 in Alternative 2, 523,125 in Alternative 3 and 68,977 in Alternative 4 (measured by test).

**Regression runs.** The execution-spec blockchain fixtures that the client has a runner for were run on the baseline and on each alternative at both milestones. One test of the runner is one fixture file, which fails when any of its cases fails. The fixture sets call the fork Bogotá, the name of its execution-layer part.

| Tree | Files that pass | Files that fail | Earlier forks and transitions (15,336 files) | Hegotá (3,428 files) | Transition to Hegotá (44 files) |
|---|---:|---:|---:|---:|---:|
| Baseline | 18,808 | 0 | 15,336 pass | 3,428 pass | 44 pass |
| Alternative 1, both milestones | 15,345 | 3,463 | 15,336 pass | 0 pass | 9 pass |
| Alternative 2, both milestones | 17,700 | 1,108 | 15,336 pass | 2,328 pass | 36 pass |
| Alternative 3, both milestones | 15,345 | 3,463 | 15,336 pass | 0 pass | 9 pass |
| Alternative 4, both milestones | 15,345 | 3,463 | 15,336 pass | 0 pass | 9 pass |

The table shows what the fixtures can and cannot establish (measured by test).

- No fixture of a fork before Hegotá fails on any tree, so no alternative changes the behaviour of an earlier fork.
- The Hegotá fixtures cannot run on Alternatives 1, 3 and 4. Each of the three adds a field to the header, so the genesis header of all 3,428 files differs, and 35 of the 44 transition files lack the proposal's commitment in a header.
- On Alternative 2, 2,328 of the 3,428 Hegotá files pass and 1,100 fail, and 8 of the 44 transition files fail. Each file is classified by one error. Of these 1,108 files, 1,067 fail on the transactions root, because the proposal changes the encoding of a frame transaction; 38 expect another rejection reason for an invalid frame transaction; and 3 have a difference in gas used as their error (`precompile_warming`, `precomps_eip2929_cancun` and `failed_tx_xcf416c53_paris`). Three more files, counted under the transactions root, also hold cases that differ in gas used (`precompile_absence`, `call_precompile_range_boundaries` and `precompiles`), so the difference appears in 34 cases of 6 files. In 15 of those cases the block uses less gas than the fixture expects, by 2,900 to 293,760 gas, and in 19 it uses more: by 47,100 gas in one case, and by 1,994,195 to 2,098,852 gas in 18 cases of `precomps_eip2929_cancun`. Every case that names an address names `0x12`, `0x13` or `0x14` (10 cases), which are the addresses where the implementation of Alternative 2 places its three verifier precompiles and which are not precompiles on the baseline. Both directions are what a precompile at those addresses would give: its address is warm from the start of a transaction, and in this implementation a call whose input is not a valid claim fails and consumes the gas forwarded to it (read in the code). The 34 cases were not traced one by one, so the report does not establish that every one of them follows from those addresses.
- Each alternative has the same counts at milestone 2 as at milestone 1.

### How the measurements were taken

One harness drives the same lifecycle on every branch, in one process, through the client's own entry points: submission through the JSON-RPC dispatcher, pool admission, construction of a block by the payload builder, import of that block on a fresh node, and admission of the same transactions on another fresh node as a peer delivers them. The harness is the same file on every branch, and one adapter per branch holds everything that a proposal defines.

- **Workloads.** "Transfer" is a frame transaction that moves value. "Contract call" is a frame transaction that writes one fresh storage slot. "Two signatures" is a transaction of an account that two keys control, with one signature of each. Two reference workloads of EIP-1559 transactions run on every tree as well.
- **Block sizes.** Each workload runs at 1, 16, 64, 128 and 256 transactions and at the fullest block. For the fullest block the harness offers the pool the number of transactions that the gas limit admits plus eight, and records what the builder includes and which limit stopped it.
- **Gas limit.** The block gas limit is 200,000,000.
- **Statistics.** Each configuration runs 3 untimed iterations and then 30 timed ones. The tables give the median, the 95th percentile (nearest rank) and the sample standard deviation. For block construction and import they are over the 30 iterations; for admission they are over every transaction offered in the 30 iterations.
- **Import paths.** The sequential path executes a block on the calling thread. The pipeline is the path that `engine_newPayload` takes: it executes the block's transactions on a thread pool and computes the state root on a pool of its own. The pipeline was measured with the default pool of 32 threads at every block size, and with a pool of one execution thread at 256 transactions and at the fullest block; in that run the state root keeps its own pool of 17 threads, so the sequential path is the measurement on one thread alone.
- **Sizes.** Sizes are uncompressed RLP. The size of a block always includes its aggregate proof, whatever the client's own size field counts.
- **Accounts.** Every sender is its own payer and sends one transaction per block, because the pool of the client admits one pending frame transaction per sender and one per payer. Every account reads its declaration at a fixed position, so the `VERIFY` frame carries no data in any alternative.
- **Baseline.** The baseline tree is built with Rust 1.93.0 and the eight other trees with Rust 1.97.1. The reference workloads, which no proposal touches, bound what that difference is worth: the sequential import of the fullest block of EIP-1559 transfers (9,521 transactions) takes 98.93 ms on the baseline and 97.36 to 101.80 ms on the eight other trees (measured).

Section H gives the machine, the flags, the parameters and the commands.

### Results: the transfer workload

One transaction:

|  | Canonical transaction, bytes | Signature bytes beside it | Submitted, bytes | Between peers, bytes | Signatures | Gas used | Gas reserved by the builder |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 180 | 0 | 180 | 182 | 1 | 26,038 | 122,822 |
| Alternative 1 | 216 | 7,740 | 7,965 | 8,073 | 1 | 521,805 | 618,597 |
| Alternative 2 | 7,947 | 0 | 7,947 | 7,950 | 1 | 519,009 | 519,009 |
| Alternative 3 | 144 | 7,740 | 7,893 | 8,001 | 1 | 521,026 | 617,854 |
| Alternative 4 | 167 | 7,740 | 7,918 | 7,921 | 1 | 66,878 | 163,746 |

The table shows where the 7,740 bytes of the signature are and what a node receives (measured).

- In Alternative 2 the signature is inside the transaction, whose canonical encoding is 7,947 bytes. In Alternatives 1, 3 and 4 the canonical transaction has 216, 144 and 167 bytes, and the signature travels beside it.
- What a node receives is about the same in the four: 7,893 to 7,965 bytes by RPC and 7,921 to 8,073 bytes from a peer, against 180 and 182 bytes on the baseline.
- The form that peers exchange is 108 bytes longer than the submitted form in Alternatives 1 and 3, and 3 bytes longer in Alternatives 2 and 4.
- One transaction adds 519,009 to 521,805 gas to a block in Alternatives 1 to 3 and 66,878 gas in Alternative 4, against 26,038 on the baseline. The difference between the alternatives is the price of the signature bytes under each proposal's provisional values (section A).
- The last column is the gas that the builder requires to be free in the block before it includes the transaction.

The fullest block at a gas limit of 200,000,000 (the column of the aggregate proof is left out, since it is 0 at milestone 1):

|  | Transactions included | The gas limit alone admits (computed) | What stopped the builder | Block gas used | Block, bytes | Block, MiB | Block bytes per transaction | Peer form of those transactions, MiB (computed) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 7,677 | 7,681 | block gas limit | 99.9% | 1,397,872 | 1.333 | 182 | 1.332 |
| Alternative 1 | 383 | 383 | block gas limit | 99.9% | 3,049,758 | 2.908 | 7,961 | 2.949 |
| Alternative 2 | 385 | 385 | block gas limit | 99.9% | 3,061,408 | 2.920 | 7,950 | 2.919 |
| Alternative 3 | 383 | 383 | block gas limit | 99.8% | 3,022,181 | 2.882 | 7,889 | 2.922 |
| Alternative 4 | 270 | 2,990 | `MAX_BLOCK_WITNESS_BYTES`, on `claim_witnesses` | 9.0% | 2,136,939 | 2.038 | 7,912 | 2.040 |

The table shows the capacity of a block under each proposal's provisional values (measured, except where an item says otherwise).

- Alternatives 1, 2 and 3 fit 383, 385 and 383 transactions. The block gas limit stops the builder, and the block has 2.908, 2.920 and 2.882 MiB.
- Alternative 4 fits 270 transactions. `MAX_BLOCK_WITNESS_BYTES` (2,097,152 bytes) stops the builder, the block has 2.038 MiB, and it uses 9.0% of its gas. The gas limit alone would admit 2,990 transactions (computed: the gas limit over the gas of one transaction; no such block was built at milestone 1).
- Post-quantum transactions alone therefore cannot fill a block of Alternative 4 at milestone 1. The ceiling of 270 is a bound in bytes, so it does not move with the gas limit.
- Without that bound, the size limit of EIP-7934 would stop a block of Alternative 4 at about 1,060 transactions (computed: 8,388,608 bytes over the 7,913 bytes that the harness records as one transaction's use of that limit; the table's 7,912 is the block's bytes over its transactions).
- The gas that such a block leaves, 181,943,360 gas in the measured block, remains available to transactions that carry no leanSPHINCS witness. This follows from the rule, and the harness did not measure a mixed block.
- For Alternatives 1, 2 and 3 the same computation puts the EIP-7934 bound at 1,053, 1,055 and 1,063 transactions, so gas binds first by a wide margin.
- The last column is the size of one transaction in the form that peers exchange, times the transactions included (computed); it stands for what the pool holds for them. It is about the bytes of the block in every alternative: at milestone 1 a block carries every signature.

Times, as median (95th percentile; standard deviation):

|  | Transactions | Admission by RPC, µs per transaction | Admission from a peer, µs per transaction | Block construction, ms | Import, sequential path, ms | Import, pipeline, all threads, ms | Import, pipeline, one execution thread, ms | Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 256 | 59.2 (61.4; 3.9) | 56.7 (59.0; 5.6) | 9.54 (9.62; 0.11) | 8.83 (9.99; 0.48) | 3.01 (3.15; 0.09) | 9.72 (10.07; 0.34) | 30 |
| Baseline | 7,677 | 60.8 (62.5; 5.4) | 57.9 (59.5; 5.7) | 318.15 (320.23; 2.42) | 270.96 (272.83; 1.30) | 65.95 (68.52; 1.41) | 271.79 (274.22; 1.00) | 30 |
| Alternative 1 | 256 | 192.8 (197.2; 5.0) | 144.4 (148.1; 11.6) | 13.89 (14.26; 0.18) | 33.23 (33.88; 0.35) | 30.98 (31.66; 0.24) | 36.75 (37.24; 0.22) | 30 |
| Alternative 1 | 383 | 193.4 (197.7; 4.1) | 144.9 (149.0; 11.8) | 20.98 (21.07; 0.10) | 49.21 (50.34; 0.48) | 46.23 (46.65; 0.22) | 54.32 (54.98; 0.37) | 30 |
| Alternative 2 | 256 | 171.2 (176.1; 7.4) | 124.1 (128.0; 8.5) | 32.28 (32.43; 0.12) | 28.35 (29.25; 0.36) | 6.69 (7.22; 0.30) | 31.92 (32.21; 0.24) | 30 |
| Alternative 2 | 385 | 171.7 (175.2; 3.7) | 124.4 (129.0; 9.0) | 48.53 (48.93; 0.17) | 42.62 (45.18; 0.82) | 9.51 (9.91; 0.20) | 47.58 (48.63; 0.45) | 30 |
| Alternative 3 | 256 | 190.6 (197.1; 6.7) | 141.8 (146.5; 12.4) | 13.41 (13.96; 0.17) | 32.78 (33.84; 0.57) | 30.95 (31.87; 0.34) | 35.80 (36.21; 0.19) | 30 |
| Alternative 3 | 383 | 190.6 (193.5; 5.7) | 142.1 (146.5; 8.7) | 20.09 (20.29; 0.10) | 48.80 (49.94; 0.38) | 45.97 (46.83; 0.38) | 53.28 (54.10; 0.32) | 30 |
| Alternative 4 | 256 | 163.1 (166.3; 2.6) | 119.0 (123.0; 9.1) | 7.65 (8.04; 0.17) | 30.43 (31.19; 0.25) | 32.31 (32.94; 0.52) | 33.79 (34.05; 0.25) | 30 |
| Alternative 4 | 270 | 164.4 (166.4; 3.7) | 119.9 (121.5; 4.9) | 16.21 (16.50; 0.19) | 32.82 (33.54; 0.39) | 34.28 (35.12; 0.29) | 35.23 (36.53; 0.44) | 30 |

The table gives the time of each stage for a block of 256 transactions and for the fullest block (measured, except where an item says otherwise).

- **Admission.** Admitting one transaction by RPC takes 193.4 µs in Alternative 1, 171.7 µs in Alternative 2, 190.6 µs in Alternative 3 and 164.4 µs in Alternative 4, against 60.8 µs on the baseline (fullest block). From a peer it takes 144.9, 124.4, 142.1 and 119.9 µs, against 57.9 µs. Each admission includes one signature verification on the calling thread, which the micro-benchmark below puts at 94.6 to 98.1 µs.
- **Block construction.** A block of 256 transactions is built in 13.89 ms in Alternative 1, 32.28 ms in Alternative 2, 13.41 ms in Alternative 3 and 7.65 ms in Alternative 4, against 9.54 ms on the baseline. Alternative 2's builder verifies every signature again while it executes the proof frame, as the baseline's builder does with its secp256k1 signatures. The builders of Alternatives 1, 3 and 4 reuse what the pool verified.
- **Block construction at the fullest block.** Alternative 4's fullest block of 270 transactions is built in 16.21 ms, about twice the time of its block of 256. For that block the harness offered 2,998 transactions, and the builder leaves out each transaction whose witness does not fit. The experiment did not separate that work from the rest.
- **Import, sequential path.** A block of 256 transactions imports in 33.23 ms in Alternative 1, 28.35 ms in Alternative 2, 32.78 ms in Alternative 3 and 30.43 ms in Alternative 4, against 8.83 ms on the baseline.
- **Import, pipeline with 32 threads.** The same block imports in 30.98 ms in Alternative 1, 6.69 ms in Alternative 2, 30.95 ms in Alternative 3 and 32.31 ms in Alternative 4, against 3.01 ms on the baseline. The fullest block imports in 46.23, 9.51, 45.97 and 34.28 ms.
- **Why the pipeline differs.** Alternative 2 verifies inside the execution of each transaction, which the pipeline runs on every thread. Alternatives 1, 3 and 4 verify in one loop on one thread before execution, so the thread pool does not help them. This is an asymmetry of the implementations, not of the proposals.
- **What parallel verification would give.** The micro-benchmark below verifies 256 signatures in 25.93 to 26.59 ms on one thread and in 1.26 to 1.27 ms on 32 threads. With the 32-thread figure in place of the one-thread figure, the pipeline import of 256 transactions would take at best about 6.17 ms in Alternative 1, 6.06 ms in Alternative 3 and 7.65 ms in Alternative 4 (estimated), against the 6.69 ms measured for Alternative 2. The estimate is a lower bound: the micro-benchmark verifies on an idle pool, where the measured figure of Alternative 2 shares its threads with execution. The two are of the same order, and the estimate does not show that one would be faster than the other.
- **One thread.** On one thread a difference remains. The fullest block imports on the one-thread pipeline in 54.32 ms in Alternative 1 and 53.28 ms in Alternative 3, with 383 transactions, and in 47.58 ms in Alternative 2, with 385 transactions. The sequential path gives 49.21 and 48.80 ms against 42.62 ms. Alternative 2 is thus 5.70 to 6.74 ms faster than Alternatives 1 and 3 on one thread. The difference is measured on the implementation that Alternatives 1 and 3 share. Whether it comes from that implementation or from work that the two proposals add to every transaction was not investigated.
- **One thread, Alternative 4.** Alternative 4's fullest block has 270 transactions, so the comparison at equal size is the block of 256: 33.79 ms on the one-thread pipeline, against 31.92 ms in Alternative 2, 35.80 ms in Alternative 3 and 36.75 ms in Alternative 1.

### Results: the contract call workload

One transaction:

|  | Canonical transaction, bytes | Signature bytes beside it | Submitted, bytes | Between peers, bytes | Signatures | Gas used | Gas reserved by the builder |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 183 | 0 | 183 | 185 | 1 | 97,920 | 214,742 |
| Alternative 1 | 219 | 7,740 | 7,968 | 8,076 | 1 | 527,910 | 710,517 |
| Alternative 2 | 7,950 | 0 | 7,950 | 7,953 | 1 | 513,009 | 610,929 |
| Alternative 3 | 147 | 7,740 | 7,896 | 8,004 | 1 | 527,131 | 709,774 |
| Alternative 4 | 170 | 7,740 | 7,921 | 7,924 | 1 | 97,920 | 255,666 |

The sizes are those of the transfer plus three bytes. The gas column needs one explanation (measured).

- The column "Gas used" is the gas that one transaction adds to the block. The client accounts gas in two dimensions and a block counts the larger total. The call uses 97,920 state gas for its new storage slot.
- In the baseline and in Alternative 4 the regular gas of the transaction is below 97,920, so the transaction adds 97,920 gas to the block. The receipts show 129,947 gas on the baseline and 170,903 gas in Alternative 4.
- In Alternatives 1, 2 and 3 the regular gas is the larger dimension: 527,910, 513,009 and 527,131 gas. The receipts show 625,830, 610,929 and 625,051 gas.

The fullest block at a gas limit of 200,000,000:

|  | Transactions included | The gas limit alone admits (computed) | What stopped the builder | Block gas used | Block, bytes | Block, MiB | Block bytes per transaction | Peer form of those transactions, MiB (computed) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 2,041 | 2,042 | block gas limit | 99.9% | 378,243 | 0.361 | 185 | 0.360 |
| Alternative 1 | 378 | 378 | block gas limit | 99.8% | 3,011,087 | 2.872 | 7,964 | 2.911 |
| Alternative 2 | 389 | 389 | block gas limit | 99.8% | 3,094,375 | 2.951 | 7,953 | 2.950 |
| Alternative 3 | 379 | 379 | block gas limit | 99.9% | 2,991,762 | 2.853 | 7,892 | 2.893 |
| Alternative 4 | 270 | 2,042 | `MAX_BLOCK_WITNESS_BYTES`, on `claim_witnesses` | 13.2% | 2,137,749 | 2.039 | 7,915 | 2.040 |

The capacity follows the transfer's (measured). Alternatives 1, 2 and 3 fit 378, 389 and 379 transactions and stop at the block gas limit. Alternative 4 fits 270 transactions, stops at `MAX_BLOCK_WITNESS_BYTES` and uses 13.2% of the block's gas, where gas alone would admit 2,042 (computed). The baseline fits 2,041.

Times, as median (95th percentile; standard deviation):

|  | Transactions | Admission by RPC, µs per transaction | Admission from a peer, µs per transaction | Block construction, ms | Import, sequential path, ms | Import, pipeline, all threads, ms | Import, pipeline, one execution thread, ms | Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 256 | 59.0 (61.5; 4.9) | 56.7 (59.3; 5.7) | 9.52 (9.60; 0.16) | 9.04 (9.94; 0.34) | 2.86 (3.05; 0.09) | 9.51 (9.83; 0.22) | 30 |
| Baseline | 2,041 | 59.7 (61.3; 2.9) | 57.3 (59.2; 3.9) | 76.35 (76.95; 0.39) | 69.88 (70.79; 0.42) | 17.66 (18.48; 0.71) | 76.28 (77.12; 0.52) | 30 |
| Alternative 1 | 256 | 192.6 (197.7; 6.5) | 144.4 (147.9; 7.3) | 13.82 (13.98; 0.07) | 33.15 (34.06; 0.41) | 30.85 (31.25; 0.17) | 37.10 (37.60; 0.34) | 30 |
| Alternative 1 | 378 | 192.5 (197.0; 3.3) | 144.5 (148.1; 7.4) | 20.44 (20.60; 0.10) | 48.68 (49.70; 0.43) | 45.31 (45.60; 0.18) | 54.07 (54.75; 0.42) | 30 |
| Alternative 2 | 256 | 171.0 (175.3; 8.0) | 124.2 (129.1; 11.8) | 32.24 (32.39; 0.09) | 28.54 (29.49; 0.40) | 6.48 (6.75; 0.16) | 32.06 (33.08; 0.42) | 30 |
| Alternative 2 | 389 | 171.2 (174.4; 3.1) | 124.9 (128.6; 10.6) | 49.07 (49.22; 0.15) | 43.70 (45.21; 0.68) | 9.46 (9.88; 0.24) | 48.40 (50.10; 0.55) | 30 |
| Alternative 3 | 256 | 190.8 (194.3; 6.6) | 141.7 (146.2; 7.8) | 13.21 (13.32; 0.06) | 32.91 (34.15; 0.48) | 30.76 (31.16; 0.32) | 35.98 (36.61; 0.34) | 30 |
| Alternative 3 | 379 | 190.5 (193.6; 3.8) | 141.8 (145.9; 9.5) | 19.48 (19.72; 0.10) | 48.46 (49.62; 0.45) | 45.31 (47.01; 0.50) | 53.01 (54.03; 0.50) | 30 |
| Alternative 4 | 256 | 163.0 (166.5; 5.5) | 118.9 (122.1; 7.1) | 7.63 (7.72; 0.03) | 30.56 (31.31; 0.31) | 32.15 (32.63; 0.23) | 33.80 (34.26; 0.40) | 30 |
| Alternative 4 | 270 | 164.2 (166.1; 4.6) | 119.6 (122.9; 5.3) | 12.88 (13.04; 0.10) | 32.83 (33.91; 0.45) | 34.02 (34.28; 0.18) | 35.78 (36.44; 0.43) | 30 |

At 256 transactions every time is within 5% of the transfer's, for every tree and every stage, and the order of the alternatives is the same (measured). The fullest blocks of the alternatives hold about as many transactions as in the transfer and take about as long. Two rows differ. The baseline's fullest block holds 2,041 transactions and not 7,677. Alternative 4's fullest block is built in 12.88 ms against 16.21 ms for the transfer, and here the harness offered 2,050 transactions and not 2,998.

### Results: the workload with two signatures

One transaction:

|  | Canonical transaction, bytes | Signature bytes beside it | Submitted, bytes | Between peers, bytes | Signatures | Gas used | Gas reserved by the builder |
|---|---:|---:|---:|---:|---:|---:|---:|
| Alternative 1 | 314 | 15,480 | 15,806 | 16,014 | 2 | 1,022,561 | 1,117,737 |
| Alternative 2 | 15,786 | 0 | 15,786 | 15,789 | 2 | 1,018,940 | 1,018,940 |
| Alternative 3 | 182 | 15,480 | 15,674 | 15,880 | 2 | 1,019,946 | 1,116,726 |
| Alternative 4 | 226 | 15,480 | 15,720 | 15,723 | 2 | 114,054 | 208,510 |

The fullest block at a gas limit of 200,000,000:

|  | Transactions included | The gas limit alone admits (computed) | What stopped the builder | Block gas used | Block, bytes | Block, MiB | Block bytes per transaction | Peer form of those transactions, MiB (computed) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Alternative 1 | 195 | 195 | block gas limit | 99.7% | 3,082,279 | 2.939 | 15,803 | 2.978 |
| Alternative 2 | 196 | 196 | block gas limit | 99.9% | 3,095,302 | 2.952 | 15,789 | 2.951 |
| Alternative 3 | 195 | 196 | block gas limit | 99.4% | 3,056,344 | 2.915 | 15,670 | 2.953 |
| Alternative 4 | 135 | 1,753 | `MAX_BLOCK_WITNESS_BYTES`, on `claim_witnesses` | 7.7% | 2,122,088 | 2.024 | 15,714 | 2.024 |

Times, as median (95th percentile; standard deviation):

|  | Transactions | Admission by RPC, µs per transaction | Admission from a peer, µs per transaction | Block construction, ms | Import, sequential path, ms | Import, pipeline, all threads, ms | Import, pipeline, one execution thread, ms | Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Alternative 1 | 195 | 348.9 (356.4; 4.2) | 255.5 (260.6; 13.1) | 13.71 (13.81; 0.06) | 44.83 (45.80; 0.37) | 44.81 (45.32; 0.32) | 49.73 (50.26; 0.34) | 30 |
| Alternative 2 | 196 | 326.4 (331.8; 4.5) | 234.2 (239.7; 15.5) | 46.46 (46.61; 0.09) | 41.21 (42.06; 0.49) | 8.41 (8.83; 0.18) | 46.12 (46.34; 0.14) | 30 |
| Alternative 3 | 195 | 348.2 (352.5; 6.7) | 251.9 (256.5; 14.1) | 13.17 (13.23; 0.04) | 44.72 (45.86; 0.47) | 44.57 (45.08; 0.19) | 48.87 (49.39; 0.27) | 30 |
| Alternative 4 | 135 | 309.9 (312.6; 3.0) | 222.0 (224.1; 5.2) | 10.56 (10.65; 0.07) | 30.84 (31.13; 0.15) | 33.07 (33.49; 0.24) | 33.48 (34.12; 0.30) | 30 |

The three tables show a transaction with two signatures, which the baseline cannot express: the default code of an account without code accepts one secp256k1 signature (measured).

- A transaction carries 15,480 bytes of signatures and uses 1,022,561 gas in Alternative 1, 1,018,940 in Alternative 2, 1,019,946 in Alternative 3 and 114,054 in Alternative 4.
- The fullest block holds 195, 196, 195 and 135 transactions, that is 390, 392, 390 and 270 signatures. Alternative 4 stops at the same 270 witnesses as in the other workloads, with 7.7% of the block's gas used.
- The fixed size of 256 transactions therefore does not fit a block in any alternative at milestone 1. The harness does not measure a size that does not fit: it records how many the builder includes (195, 196, 195 and 135), and the fullest block is the row to read.
- Admission takes about twice the time of a transaction with one signature: 348.9, 326.4, 348.2 and 309.9 µs by RPC.
- The import of the fullest block repeats the pattern of the transfer: 44.81 ms, 8.41 ms, 44.57 ms and 33.07 ms on the pipeline with 32 threads.

### Results: block size and time against the number of transactions

The transfer workload at every block size (medians):

|  | Block size | Included | Block, bytes | Block gas used | Construction, ms (median) | Import, sequential, ms | Import, pipeline, ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 1 | 1 | 835 | 26,038 | 0.15 | 0.14 | 0.60 |
| Baseline | 16 | 16 | 3,567 | 416,608 | 0.71 | 0.76 | 0.76 |
| Baseline | 64 | 64 | 12,303 | 1,666,432 | 2.48 | 2.44 | 1.30 |
| Baseline | 128 | 128 | 23,951 | 3,332,864 | 4.82 | 4.55 | 1.82 |
| Baseline | 256 | 256 | 47,247 | 6,665,728 | 9.54 | 8.83 | 3.01 |
| Baseline | max | 7,677 | 1,397,872 | 199,893,726 | 318.15 | 270.96 | 65.95 |
| Alternative 1 | 1 | 1 | 8,651 | 521,805 | 0.17 | 0.24 | 0.73 |
| Alternative 1 | 16 | 16 | 128,069 | 8,348,880 | 0.99 | 2.29 | 2.61 |
| Alternative 1 | 64 | 64 | 510,198 | 33,395,448 | 3.50 | 8.43 | 8.44 |
| Alternative 1 | 128 | 128 | 1,019,702 | 66,790,824 | 6.95 | 16.81 | 15.89 |
| Alternative 1 | 256 | 256 | 2,038,710 | 133,581,672 | 13.89 | 33.23 | 30.98 |
| Alternative 1 | max | 383 | 3,049,758 | 199,850,739 | 20.98 | 49.21 | 46.23 |
| Alternative 2 | 1 | 1 | 8,605 | 519,009 | 0.24 | 0.22 | 0.62 |
| Alternative 2 | 16 | 16 | 127,857 | 8,304,144 | 2.15 | 1.99 | 1.08 |
| Alternative 2 | 64 | 64 | 509,458 | 33,216,576 | 8.14 | 7.41 | 2.29 |
| Alternative 2 | 128 | 128 | 1,018,258 | 66,433,152 | 16.15 | 14.31 | 3.75 |
| Alternative 2 | 256 | 256 | 2,035,858 | 132,866,304 | 32.28 | 28.35 | 6.69 |
| Alternative 2 | max | 385 | 3,061,408 | 199,818,465 | 48.53 | 42.62 | 9.51 |
| Alternative 3 | 1 | 1 | 8,579 | 521,026 | 0.16 | 0.24 | 0.73 |
| Alternative 3 | 16 | 16 | 126,917 | 8,336,416 | 0.94 | 2.28 | 2.60 |
| Alternative 3 | 64 | 64 | 505,590 | 33,345,592 | 3.38 | 8.39 | 8.33 |
| Alternative 3 | 128 | 128 | 1,010,486 | 66,691,112 | 6.68 | 16.51 | 15.93 |
| Alternative 3 | 256 | 256 | 2,020,278 | 133,382,248 | 13.41 | 32.78 | 30.95 |
| Alternative 3 | max | 383 | 3,022,181 | 199,552,382 | 20.09 | 48.80 | 45.97 |
| Alternative 4 | 1 | 1 | 8,606 | 66,878 | 0.14 | 0.23 | 0.75 |
| Alternative 4 | 16 | 16 | 127,290 | 1,070,048 | 0.60 | 2.12 | 2.67 |
| Alternative 4 | 64 | 64 | 507,066 | 4,280,120 | 1.98 | 7.83 | 8.66 |
| Alternative 4 | 128 | 128 | 1,013,434 | 8,560,168 | 3.82 | 15.60 | 16.51 |
| Alternative 4 | 256 | 256 | 2,026,171 | 17,120,360 | 7.65 | 30.43 | 32.31 |
| Alternative 4 | max | 270 | 2,136,939 | 18,056,640 | 16.21 | 32.82 | 34.28 |

The table shows that sizes and times grow about linearly with the number of transactions in every alternative (measured), with two exceptions: the pipeline has a fixed cost of 0.60 to 0.75 ms, and Alternative 4's fullest block is built in 16.21 ms with 270 transactions where the block of 256 is built in 7.65 ms, which the report does not explain. A block with one transaction has 8,579 to 8,651 bytes, against 835 bytes on the baseline. Alternative 4's rows use about an eighth of the gas of the other three at equal size, and its last row stops at 270 transactions.

### Results: the verification micro-benchmark

The harness also times the function with which each client verifies one signature: 1,000 single verifications, and batches of 256 verifications on one thread and on 32 threads.

|  | Scheme | Signature, bytes | One verification, µs (median) | p95 | sd | Samples | 256 on 1 thread, ms | 256 on 32 threads, ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | secp256k1 | 65 | 21.1 | 21.8 | 3.7 | 1000 | 5.47 | 0.57 |
| Alternative 1 | leanSPHINCS | 7740 | 95.5 | 98.3 | 7.9 | 1000 | 26.07 | 1.26 |
| Alternative 2 | leanSPHINCS | 7740 | 98.1 | 98.5 | 10.2 | 1000 | 26.59 | 1.27 |
| Alternative 3 | leanSPHINCS | 7740 | 98.1 | 98.7 | 8.1 | 1000 | 26.15 | 1.26 |
| Alternative 4 | leanSPHINCS | 7740 | 94.6 | 97.5 | 5.7 | 1000 | 25.93 | 1.27 |

The table shows that the four alternatives pay the same price for one verification, since they call the same function (measured). One leanSPHINCS verification takes 94.6 to 98.1 µs, 4.5 to 4.6 times one secp256k1 verification. A batch of 256 takes about 26 ms on one thread and about 1.3 ms on 32 threads, which is the bound used above for parallel verification. Alternative 4's adapter times the client's wrapper of that function, which adds a length check and a concatenation.

## C. Milestone 2: aggregation by the block builder

### What the four alternatives share

- **Scope.** Users sign and submit as at milestone 1. The mempool, its wrapper or pooled form and the peer-to-peer messages do not change: a pooled transaction still travels with its signature. Only the block changes.
- **Backend.** The aggregation is leanVM's recursive aggregation, with its experimental prover, at the revision that the native verification of milestone 1 comes from. One module, byte-identical on every branch, wraps it in two functions: one makes a proof from a list of signatures with their public keys and messages, and one verifies a proof against a list of public keys and messages.
- **Proof tree.** A proof is built as a tree: leaves of at most 512 signatures, nodes of at most 16 children, code rate 1/2. The tree is built one node after another, because the prover allows one proof at a time in a process.
- **Statement.** The aggregate proof covers exactly the leanSPHINCS signatures of the block, as pairs of a public key and a message, with the message resolved: a zero or empty message stands for the transaction's signature hash. A node that imports the block rebuilds the pairs from the block and verifies the proof against them, so a missing, substituted or extra pair makes the block invalid.
- **Bounds.** A block without leanSPHINCS signatures carries an empty proof. A proof longer than 1 MiB, the `MAX_DEPENDENCY_PROOF_BYTES` of EIP-8288, is invalid on every branch.
- **Builder.** The builder makes the proof once, when the payload is finalized, from the signatures of the transactions that the block includes. The pool verified each of them.
- **Activation.** The aggregated block is valid from IStar.

### The prover alone

A standalone benchmark runs the backend outside the client, as a block builder would run it: one process per configuration, on the machine of every other timing, with 30 measured iterations per configuration (10 in the sweep of threads). "Native verify" is the verification of each signature of the batch, one by one, on one thread.

Batch size, with leaves of 512 signatures, nodes of 16 children, rate 1/2 and all threads:

| Signatures | Leaves | Proving, median s | p95 s | sd / mean | Signatures / s | Proof, bytes | Proof / raw signatures | Verify, median ms | Native verify, median ms | Verify / native | Peak memory, GiB |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 0.036 | 0.038 | 3.6% | 28 | 202,200 | 26.124 | 7.23 | 0.10 | 76.095 | 0.24 |
| 2 | 1 | 0.034 | 0.036 | 1.7% | 58 | 214,088 | 13.830 | 7.27 | 0.19 | 37.653 | 0.25 |
| 4 | 1 | 0.037 | 0.039 | 2.6% | 107 | 231,848 | 7.489 | 7.25 | 0.38 | 19.287 | 0.27 |
| 8 | 1 | 0.044 | 0.050 | 6.0% | 183 | 223,204 | 3.605 | 7.62 | 0.76 | 9.999 | 0.31 |
| 16 | 1 | 0.072 | 0.090 | 10.4% | 222 | 224,280 | 1.811 | 7.85 | 1.51 | 5.212 | 0.43 |
| 32 | 1 | 0.106 | 0.149 | 14.1% | 301 | 272,320 | 1.099 | 7.89 | 3.04 | 2.600 | 0.66 |
| 64 | 1 | 0.184 | 0.213 | 6.8% | 348 | 290,784 | 0.587 | 8.41 | 6.01 | 1.399 | 0.98 |
| 128 | 1 | 0.313 | 0.317 | 0.7% | 409 | 300,956 | 0.304 | 8.78 | 12.24 | 0.717 | 1.70 |
| 256 | 1 | 0.605 | 0.608 | 0.4% | 423 | 310,840 | 0.157 | 9.13 | 24.87 | 0.367 | 3.08 |
| 512 | 1 | 1.224 | 1.232 | 0.3% | 418 | 323,368 | 0.082 | 9.54 | 48.51 | 0.197 | 4.09 |
| 1,024 | 2 | 2.673 | 2.698 | 0.6% | 383 | 300,768 | 0.038 | 10.08 | 98.34 | 0.102 | 4.14 |
| 2,048 | 4 | 5.292 | 5.331 | 0.4% | 387 | 308,564 | 0.019 | 10.47 | 196.00 | 0.053 | 4.16 |
| 4,096 | 8 | 10.595 | 10.667 | 0.3% | 387 | 320,520 | 0.010 | 10.92 | 384.48 | 0.028 | 4.17 |

The table gives the cost and the benefit of one aggregate proof against the number of signatures (measured by the standalone benchmark, except where an item says otherwise).

- **Proof size.** The proof has 202,200 bytes for one signature, 290,784 bytes for 64 and 323,368 bytes for 512, and 300,768 to 320,520 bytes from 1,024 to 4,096 signatures. The size does not grow monotonically with the batch.
- **Proving time.** Proving takes 0.036 s for one signature, 0.605 s for 256, 1.224 s for 512 and 10.595 s for 4,096. From 128 signatures up, the prover handles 383 to 423 signatures per second on this machine.
- **Break-even for size.** The smallest measured batch whose proof is smaller than its signatures is 64, where the proof has 0.587 times their bytes. At 32 signatures the proof has 1.099 times their bytes.
- **Break-even for verification time, one thread.** Verifying the proof takes 7.23 ms for one signature and 10.92 ms for 4,096. The smallest measured batch that verifies faster as a proof than signature by signature on one thread is 128: 8.78 ms against 12.24 ms. At 64 signatures the proof takes 8.41 ms and the signatures 6.01 ms.
- **Break-even for verification time, 32 threads.** Against native verification on many threads the break-even is higher. The micro-benchmark of section B verifies 256 signatures in 1.26 to 1.27 ms on 32 threads, and the proof of 256 signatures verifies in 9.13 ms. If the 32-thread figure scaled linearly, native verification would reach the 10.47 ms of the proof of 2,048 signatures at about 2,100 signatures (estimated).
- **Proving budgets.** A budget of one second holds the measured batch of 256 signatures (0.605 s) and not the batch of 512 (1.224 s). A budget of two seconds holds 512 and not 1,024 (2.673 s). At the measured rates, about 400 signatures fit in one second and about 800 in two (estimated).
- **Memory.** The peak resident memory of the prover grows from 0.24 GiB for one signature to 4.09 GiB for 512, and stays at 4.14 to 4.17 GiB from 1,024 to 4,096 signatures: with leaves of 512, memory stops growing with the batch.

Leaf size, at 2,048 signatures (the columns of the 95th percentile, the variability and the comparison with native verification are left out):

| Leaf size | Proving, median s | Signatures / s | Proof, bytes | Verify, median ms | Peak memory, GiB |
|---:|---:|---:|---:|---:|---:|
| 128 | 6.098 | 336 | 311,304 | 11.08 | 3.56 |
| 256 | 5.455 | 375 | 308,600 | 10.72 | 3.13 |
| 512 | 5.292 | 387 | 308,564 | 10.47 | 4.16 |
| 1,024 | 5.255 | 390 | 299,328 | 10.06 | 7.68 |
| 2,048 | 5.653 | 362 | 359,876 | 10.60 | 21.31 |

The table shows that the leaf of 512 signatures, which the clients use, is within 1% of the fastest leaf (5.292 s against 5.255 s) with about half its memory (4.16 GiB against 7.68 GiB). One leaf of 2,048 signatures needs 21.31 GiB (measured by the standalone benchmark).

Code rate, at 512 signatures:

| Rate | Proving, median s | Signatures / s | Proof, bytes | Verify, median ms | Peak memory, GiB |
|---:|---:|---:|---:|---:|---:|
| 1/2 | 1.224 | 418 | 323,368 | 9.54 | 4.09 |
| 1/4 | 1.506 | 340 | 228,276 | 7.26 | 4.10 |
| 1/8 | 2.103 | 243 | 191,632 | 6.36 | 5.24 |
| 1/16 | 3.310 | 155 | 172,660 | 5.95 | 8.86 |

The table shows the trade that the code rate offers: a lower rate gives a smaller proof that verifies faster and takes longer to make. At rate 1/16 the proof has 172,660 bytes in place of 323,368 and verifies in 5.95 ms in place of 9.54 ms, and proving takes 3.310 s in place of 1.224 s (measured by the standalone benchmark). The clients of this experiment use rate 1/2.

Prover threads, at 512 signatures:

| Threads | Proving, median s | Signatures / s | Proof, bytes | Verify, median ms | Peak memory, GiB |
|---:|---:|---:|---:|---:|---:|
| 1 | 4.716 | 109 | 323,368 | 9.45 | 3.54 |
| 2 | 2.760 | 186 | 323,368 | 9.41 | 3.81 |
| 4 | 1.912 | 268 | 323,368 | 9.44 | 3.94 |
| 8 | 1.577 | 325 | 323,368 | 9.47 | 4.02 |
| 16 | 1.232 | 416 | 323,368 | 9.46 | 4.09 |
| default | 1.224 | 418 | 323,368 | 9.54 | 4.09 |

The table shows that the prover does not scale with the cores: 16 threads prove 512 signatures in 1.232 s, 3.8 times faster than one thread (4.716 s). The size of the proof and its verification time do not depend on the prover's threads (measured by the standalone benchmark).

4,096 signatures with leaves at rate 1/2 and nodes at rate 1/8:

| Rates | Proving, median s | Signatures / s | Proof, bytes | Verify, median ms | Peak memory, GiB |
|---:|---:|---:|---:|---:|---:|
| 1/2, 1/8 | 11.237 | 365 | 188,032 | 7.89 | 4.16 |

The row shows a configuration that keeps the leaves fast and shrinks the root: against the default tree at 4,096 signatures, the proof has 188,032 bytes in place of 320,520 and verifies in 7.89 ms in place of 10.92 ms, and proving takes 11.237 s in place of 10.595 s (measured by the standalone benchmark).

**Two hosts.** The same campaign ran on a second machine with the same processor.

| | Host of every timing table | Replica |
|---|---|---|
| Processor | AMD Ryzen 9 9950X3D, 16 cores, 32 threads | same |
| Memory | 2 × 32 GB DDR5, running at 4800 MT/s | 4 × 32 GB DDR5, running at 3600 MT/s |
| Operating system | Debian 13, Linux x86_64 | same |
| Toolchain | Rust 1.97.1 | Rust 1.97.1 |

The comparison of the two hosts says what bounds the prover (measured by the standalone benchmark).

- The proof sizes are identical on both hosts for every configuration: the proofs are deterministic.
- The quantities that use one thread agree within 3.6%: verifying a proof, verifying the signatures one by one, and proving with one thread.
- Proving on many threads is about 23% slower on the replica at every batch size from 128 signatures up, for example 13.1 s against 10.6 s for 4,096 signatures. The gap grows with the number of threads: 7% at 2 threads, 13% at 4, 16% at 8 and 22% at 16.
- The gap grows with the number of threads while the one-thread quantities agree, which is what a limit in memory bandwidth would give. The experiment did not measure the cause: the two hosts also differ in installed memory, in swap and in the build of the benchmark binary. Every proving time in this report is that of the first host and holds for that machine.

### What each alternative changes

**Alternative 1** takes the block of EIP-8288. The body's list `dependency_witnesses` is gone and the block carries `dependency_proof`. The header replaces `dependency_witnesses_hash` with `dependency_proof_hash`, the Keccak-256 hash of the proof, and `block_deps_hash`, a digest of the block's dependencies. The Engine API replaces `dependencyWitnesses` with `dependencyProof`. The gas changes: EIP-8288's `dependency_proof_gas`, 30,000 gas per declared triple with duplicates included, replaces `LEANSPHINCS_WITNESS_GAS`, 495,360 gas per distinct dependency. Transactions, accounts, the wrapper and `eth/73` do not change. Three points are assumptions, because EIP-8288 leaves them open: `DEPS_HASH` is Keccak-256 over the `data_hash || verification_key_hash` of the dependencies in their order; the proof is stored with the block and travels in the block-bodies message after the other items of the body; and the proof gas enters both sides of the comparison with the calldata floor.

**Alternative 2** strips proofs, the path that its Aggregation rationale describes. In a block, the `data` of a proof frame may be the RLP list `[claim, proof_length]` in place of `key || msg || proof`. A frame may be stripped only if its verifier is `LEANSPHINCS_VERIFIER`, both proof flags are clear and `proof_length` is 7,740. A committed proof is never stripped, because the backend proves pairs of a key and a message and cannot show that a signature hashes to a digest. A stripped proof frame does not call its verifier: it is charged its whole execution limit, and its claim holds because the aggregate proof covers it. The block carries `aggregate_proof`, the header `aggregate_proof_hash` and the Engine API `aggregateProof`; these are the alternative's first changes of the block, the header and the Engine API. Gas does not change, as the text says. Two points are assumptions: the encoding of a stripped frame, and the transaction hash, which is the hash of the encoding that the block carries, so a stripped transaction has another hash in the block than it had in the pool. The pool and the RPC reject a stripped transaction.

**Alternative 3** takes the same block as Alternative 1. Its dependencies are derived from the `LEANSPHINCS` entries of the signature list, and `dependency_proof_gas` is counted per entry.

**Alternative 4** takes the path that its text names, a new version byte of `claim_witnesses`. From IStar the byte string is empty when the block has no dependencies, and it is `0x01 || rlp([aggregate_proof, [witness, ...]])` otherwise: the proof covers the dependencies whose verifier is `LEANSPHINCS_VERIFIER`, and the list holds the raw witnesses of the other dependencies. Transactions, the transaction hash, `HASCLAIM`, accounts, the pooled form, the header field, the Engine API field and the consensus-layer field do not change. Gas does not change either: the text names a later discount without defining it, so a leanSPHINCS claim still pays `13200 + 4 × 7740` gas. Two points are assumptions: the encoding, and that version `0x00` is not accepted from IStar. `MAX_BLOCK_WITNESS_BYTES` still bounds `claim_witnesses`, and the builder reserves 1 MiB for the proof from the first leanSPHINCS dependency.

The four do not count the aggregate proof toward the size limit of EIP-7934 in the same way: Alternatives 1, 2 and 3 leave it out, and Alternative 4 counts it, because `claim_witnesses` is in the body. No measured block comes near the limit either way.

### Correctness

**Each implementation's own suite.** Milestone 2 added 34 tests to Alternative 1 (15 on whole blocks, 3 on the EVM, 16 unit tests), 44 to Alternative 2 (19, 10 and 15), 34 to Alternative 3 (the same set as Alternative 1's) and 28 to Alternative 4 (19, 3 and 6). These counts were taken before the aggregated block moved to IStar. The move kept every test with the same coverage and added tests for an LStar block that carries the proof together with `burned_fees`, for an IStar block without `burned_fees`, for a chain that crosses both forks, and for the header encodings.

Each suite rejects the following blocks on both import paths (measured by test): a block whose proof misses one of its signatures; a block whose proof is for another message or another key; a block with a damaged or a missing proof; a block whose header does not commit to its proof; and a block in a form that its fork does not allow. The last case is, in the four, a block that carries a proof or a stripped frame before IStar, and, in Alternatives 1, 3 and 4, a block that keeps raw signatures from IStar. Every suite also asserts that `engine_newPayload` answers `INVALID` to a block whose proof does not hold. Alternative 2's suite asserts each rejection on three paths: the sequential path, and the pipeline with and without a block access list.

**The twelve common checks.** The twelve checks pass on the tree of every alternative at IStar (measured by test). The faults at pool admission are those of milestone 1, because admission does not change; Alternative 2 adds that the pool refuses a stripped transaction. The faults at block import are stated against the aggregate proof.

| Fault at block import | Alternatives 1 and 3 | Alternative 2 | Alternative 4 |
|---|---|---|---|
| Invalid | one bit of the proof flipped | one bit of the proof flipped | one bit of the proof flipped |
| Another key | proof of another key's signature | proof of another key's signature | proof of another key's signature |
| Malformed | proof short, long, or over 1 MiB | proof short or long; wrong `proof_length` | proof short, long, or over 1 MiB |
| Missing | empty proof; no proof | empty proof; proof of one of two claims | no proof |
| Mismatch | one signature more; wrong header hashes; witness list kept | wrong header hash; frame that may not be stripped | one signature more; wrong header hash; version `0x00` |

The table gives the main variants; every one is refused on both import paths.

- No alternative records a fault as impossible to express at either layer.
- Both import paths now refuse a wrong header commitment in Alternatives 1 and 3, where at milestone 1 the pipeline alone refused it.
- The verification of the aggregate proof answers yes or no, so every fault of the proof itself gives the same error, and the check cannot tell a flipped bit from a proof of another statement.
- The block of the check holds one transaction with one signature. For Alternatives 1, 3 and 4 a proof that covers one signature fewer is therefore no proof at all in the check, and it is each implementation's own suite that rejects a proof of one of two signatures.

**Migration.** The migration of an existing account passes at IStar with the same 133,110 gas. The first transaction that the new key authorizes uses 58,544 gas in Alternative 1, 519,009 in Alternative 2, 57,765 in Alternative 3 and 68,977 in Alternative 4 (measured by test).

**Regression runs.** The fixture runs of section B were repeated on the milestone-2 trees, and each alternative has the same counts as at milestone 1 (measured by test).

**Stateless execution.** The stateless guest of the client rejects these blocks at both milestones. In Alternatives 1 and 3 it refuses a block that declares dependencies, and milestone 2 changes one line of it. In Alternatives 2 and 4 it refuses a leanSPHINCS signature whenever the verification code is not linked into its build, and Alternative 4 does not change it at milestone 2. In Alternative 2 milestone 2 adds a rejection of a block with a stripped frame or a non-empty aggregate proof (48 production lines added and 4 deleted, section D).

### Results: the transfer workload

One transaction:

|  | Canonical transaction, bytes | Signature bytes beside it | Submitted, bytes | Between peers, bytes | Signatures | Gas used | Gas reserved by the builder |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 180 | 0 | 180 | 182 | 1 | 26,038 | 122,822 |
| Alternative 1 | 216 | 7,740 | 7,965 | 8,073 | 1 | 56,445 | 153,237 |
| Alternative 2 | 7,947 | 0 | 7,947 | 7,950 | 1 | 519,009 | 519,009 |
| Alternative 3 | 144 | 7,740 | 7,893 | 8,001 | 1 | 55,666 | 152,494 |
| Alternative 4 | 167 | 7,740 | 7,918 | 7,921 | 1 | 66,878 | 163,746 |

The table shows that a transaction is the same object as at milestone 1: every size is unchanged, in the four alternatives (measured). The gas changes in Alternatives 1 and 3, to 56,445 and 55,666 gas from 521,805 and 521,026. It does not change in Alternatives 2 and 4, at 519,009 and 66,878 gas.

The fullest block at a gas limit of 200,000,000:

|  | Transactions included | The gas limit alone admits (computed) | What stopped the builder | Block gas used | Block, bytes | of which aggregate proof | Block, MiB | Block bytes per transaction | Peer form of those transactions, MiB (computed) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 7,677 | 7,681 | block gas limit | 99.9% | 1,397,872 | 0 | 1.333 | 182 | 1.332 |
| Alternative 1 | 3,541 | 3,543 | block gas limit | 99.9% | 1,072,402 | 299,736 | 1.023 | 303 | 27.262 |
| Alternative 2 | 385 | 385 | block gas limit | 99.9% | 372,225 | 290,680 | 0.355 | 965 | 2.919 |
| Alternative 3 | 3,591 | 3,592 | block gas limit | 99.9% | 847,102 | 322,088 | 0.808 | 236 | 27.401 |
| Alternative 4 | 2,989 | 2,990 | block gas limit | 99.9% | 805,678 | 299,832 | 0.768 | 269 | 22.579 |

The table shows the fullest block of each alternative; the block gas limit stops the builder in the four (measured). The discussion of capacity and size follows the comparison of the two milestones below. The last column is unchanged in kind from milestone 1: the pool still holds every signature, for example 27.262 MiB for the 3,541 transactions of Alternative 1 (computed: 8,073 bytes each), whose block has 1.023 MiB.

Times, as median (95th percentile; standard deviation):

|  | Transactions | Admission by RPC, µs per transaction | Admission from a peer, µs per transaction | Block construction, ms | Import, sequential path, ms | Import, pipeline, all threads, ms | Import, pipeline, one execution thread, ms | Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 256 | 59.2 (61.4; 3.9) | 56.7 (59.0; 5.6) | 9.54 (9.62; 0.11) | 8.83 (9.99; 0.48) | 3.01 (3.15; 0.09) | 9.72 (10.07; 0.34) | 30 |
| Baseline | 7,677 | 60.8 (62.5; 5.4) | 57.9 (59.5; 5.7) | 318.15 (320.23; 2.42) | 270.96 (272.83; 1.30) | 65.95 (68.52; 1.41) | 271.79 (274.22; 1.00) | 30 |
| Alternative 1 | 256 | 178.7 (183.3; 9.4) | 128.9 (134.4; 8.6) | 637.54 (659.01; 10.01) | 14.23 (15.85; 0.54) | 14.05 (15.37; 0.65) | 15.41 (15.96; 0.35) | 30 |
| Alternative 1 | 3,541 | 178.4 (182.4; 4.6) | 127.5 (129.4; 4.6) | 8,921.97 (9,003.06; 43.32) | 64.44 (67.61; 1.09) | 51.24 (53.04; 0.81) | 73.16 (74.24; 0.68) | 30 |
| Alternative 2 | 256 | 173.2 (178.3; 5.1) | 125.9 (129.8; 11.4) | 641.68 (648.14; 4.22) | 14.57 (16.59; 0.83) | 13.71 (14.76; 0.38) | 15.17 (15.79; 0.39) | 30 |
| Alternative 2 | 385 | 173.7 (177.7; 7.1) | 125.9 (129.9; 8.1) | 968.14 (981.29; 7.07) | 16.66 (17.96; 0.90) | 15.41 (16.67; 1.04) | 18.13 (18.98; 0.60) | 30 |
| Alternative 3 | 256 | 176.9 (181.9; 7.7) | 126.9 (131.2; 9.2) | 618.59 (630.33; 9.75) | 14.25 (16.00; 1.05) | 13.88 (14.55; 0.31) | 14.98 (15.71; 0.43) | 30 |
| Alternative 3 | 3,591 | 176.8 (181.2; 8.7) | 126.7 (128.5; 8.1) | 9,296.29 (9,363.31; 27.26) | 64.45 (66.15; 0.96) | 52.26 (54.01; 0.73) | 71.60 (72.64; 0.55) | 30 |
| Alternative 4 | 256 | 164.8 (169.1; 8.6) | 118.0 (123.4; 9.3) | 609.50 (613.67; 5.73) | 14.37 (16.20; 0.89) | 13.54 (14.03; 0.27) | 15.08 (15.69; 0.54) | 30 |
| Alternative 4 | 2,989 | 163.6 (167.4; 4.6) | 117.4 (119.3; 4.1) | 7,612.61 (7,664.11; 28.92) | 54.41 (58.05; 1.32) | 40.99 (41.63; 0.53) | 57.86 (58.81; 0.70) | 30 |

The table shows where the time of milestone 2 is (measured): block construction takes hundreds of milliseconds to seconds, because it includes the proof, and import takes tens of milliseconds. The points after the comparison of the two milestones discuss both.

### Results: the contract call workload

One transaction:

|  | Canonical transaction, bytes | Signature bytes beside it | Submitted, bytes | Between peers, bytes | Signatures | Gas used | Gas reserved by the builder |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 183 | 0 | 183 | 185 | 1 | 97,920 | 214,742 |
| Alternative 1 | 219 | 7,740 | 7,968 | 8,076 | 1 | 97,920 | 245,157 |
| Alternative 2 | 7,950 | 0 | 7,950 | 7,953 | 1 | 513,009 | 610,929 |
| Alternative 3 | 147 | 7,740 | 7,896 | 8,004 | 1 | 97,920 | 244,414 |
| Alternative 4 | 170 | 7,740 | 7,921 | 7,924 | 1 | 97,920 | 255,666 |

The fullest block at a gas limit of 200,000,000:

|  | Transactions included | The gas limit alone admits (computed) | What stopped the builder | Block gas used | Block, bytes | of which aggregate proof | Block, MiB | Block bytes per transaction | Peer form of those transactions, MiB (computed) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 2,041 | 2,042 | block gas limit | 99.9% | 378,243 | 0 | 0.361 | 185 | 0.360 |
| Alternative 1 | 2,040 | 2,042 | block gas limit | 99.9% | 760,524 | 308,956 | 0.725 | 372 | 15.712 |
| Alternative 2 | 389 | 389 | block gas limit | 99.8% | 372,120 | 288,568 | 0.355 | 955 | 2.950 |
| Alternative 3 | 2,040 | 2,042 | block gas limit | 99.9% | 613,516 | 308,828 | 0.585 | 300 | 15.572 |
| Alternative 4 | 2,040 | 2,042 | block gas limit | 99.9% | 661,629 | 310,044 | 0.631 | 324 | 15.416 |

Times, as median (95th percentile; standard deviation):

|  | Transactions | Admission by RPC, µs per transaction | Admission from a peer, µs per transaction | Block construction, ms | Import, sequential path, ms | Import, pipeline, all threads, ms | Import, pipeline, one execution thread, ms | Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 256 | 59.0 (61.5; 4.9) | 56.7 (59.3; 5.7) | 9.52 (9.60; 0.16) | 9.04 (9.94; 0.34) | 2.86 (3.05; 0.09) | 9.51 (9.83; 0.22) | 30 |
| Baseline | 2,041 | 59.7 (61.3; 2.9) | 57.3 (59.2; 3.9) | 76.35 (76.95; 0.39) | 69.88 (70.79; 0.42) | 17.66 (18.48; 0.71) | 76.28 (77.12; 0.52) | 30 |
| Alternative 1 | 256 | 179.6 (184.3; 6.5) | 129.2 (134.3; 8.5) | 593.83 (600.17; 3.48) | 14.49 (15.26; 0.43) | 14.04 (14.49; 0.30) | 15.61 (16.27; 0.49) | 30 |
| Alternative 1 | 2,040 | 177.7 (181.5; 6.3) | 127.7 (129.7; 5.8) | 5,148.98 (5,429.31; 88.43) | 42.87 (43.87; 0.55) | 34.78 (35.40; 0.46) | 50.17 (50.96; 0.51) | 30 |
| Alternative 2 | 256 | 173.0 (178.3; 5.9) | 125.9 (131.1; 9.2) | 631.83 (655.38; 15.30) | 14.58 (15.40; 0.38) | 13.60 (14.09; 0.22) | 15.56 (16.24; 0.45) | 30 |
| Alternative 2 | 389 | 173.2 (178.0; 8.1) | 125.7 (128.9; 8.5) | 954.34 (972.68; 9.79) | 16.65 (21.20; 1.38) | 15.11 (15.78; 0.39) | 18.26 (18.66; 0.38) | 30 |
| Alternative 3 | 256 | 178.3 (182.9; 7.9) | 127.5 (131.6; 9.7) | 591.90 (602.16; 4.42) | 14.12 (14.84; 0.34) | 13.72 (14.18; 0.35) | 14.86 (15.63; 0.37) | 30 |
| Alternative 3 | 2,040 | 177.9 (181.1; 5.3) | 126.8 (128.7; 6.3) | 5,138.67 (5,155.17; 9.67) | 41.85 (43.48; 0.61) | 34.10 (35.28; 0.60) | 48.41 (49.42; 0.54) | 30 |
| Alternative 4 | 256 | 165.0 (171.5; 11.3) | 118.7 (125.9; 13.6) | 606.65 (618.45; 4.90) | 14.62 (15.68; 0.46) | 13.48 (14.68; 0.44) | 15.32 (16.04; 0.54) | 30 |
| Alternative 4 | 2,040 | 162.9 (166.9; 4.4) | 117.3 (119.2; 4.6) | 5,112.10 (5,212.65; 37.40) | 41.71 (42.78; 0.47) | 31.46 (32.27; 0.51) | 47.40 (49.99; 1.24) | 30 |

The three tables show a workload in which the signature stops costing block capacity in three of the alternatives (measured).

- In Alternatives 1, 3 and 4 the transaction adds 97,920 gas to the block, the state gas of its new storage slot, as on the baseline: the regular gas is now the smaller dimension in the three. The fullest block holds 2,040 transactions in each, against 2,041 on the baseline. The receipts show 160,470, 159,691 and 170,903 gas, against 129,947 on the baseline.
- In Alternative 2 the transaction adds 513,009 gas, as at milestone 1, and the fullest block holds 389 transactions.
- The fullest blocks of Alternatives 1, 3 and 4 hold the same 2,040 signatures and are built in 5,148.98, 5,138.67 and 5,112.10 ms. Their blocks have 760,524, 613,516 and 661,629 bytes, of which the aggregate proof is 308,956, 308,828 and 310,044 bytes; the rest follows the size of each alternative's transaction.

### Results: the workload with two signatures

One transaction:

|  | Canonical transaction, bytes | Signature bytes beside it | Submitted, bytes | Between peers, bytes | Signatures | Gas used | Gas reserved by the builder |
|---|---:|---:|---:|---:|---:|---:|---:|
| Alternative 1 | 314 | 15,480 | 15,806 | 16,014 | 2 | 91,841 | 187,017 |
| Alternative 2 | 15,786 | 0 | 15,786 | 15,789 | 2 | 1,018,940 | 1,018,940 |
| Alternative 3 | 182 | 15,480 | 15,674 | 15,880 | 2 | 89,226 | 186,006 |
| Alternative 4 | 226 | 15,480 | 15,720 | 15,723 | 2 | 114,054 | 208,510 |

The fullest block at a gas limit of 200,000,000:

|  | Transactions included | The gas limit alone admits (computed) | What stopped the builder | Block gas used | Block, bytes | of which aggregate proof | Block, MiB | Block bytes per transaction | Peer form of those transactions, MiB (computed) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Alternative 1 | 2,176 | 2,177 | block gas limit | 99.9% | 1,013,120 | 322,600 | 0.966 | 465 | 33.232 |
| Alternative 2 | 196 | 196 | block gas limit | 99.9% | 352,506 | 290,072 | 0.336 | 1,795 | 2.951 |
| Alternative 3 | 2,240 | 2,241 | block gas limit | 99.9% | 734,400 | 321,512 | 0.700 | 328 | 33.923 |
| Alternative 4 | 1,752 | 1,753 | block gas limit | 99.9% | 698,617 | 298,456 | 0.666 | 398 | 26.271 |

Times, as median (95th percentile; standard deviation):

|  | Transactions | Admission by RPC, µs per transaction | Admission from a peer, µs per transaction | Block construction, ms | Import, sequential path, ms | Import, pipeline, all threads, ms | Import, pipeline, one execution thread, ms | Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Alternative 1 | 256 | 338.1 (345.2; 8.4) | 238.3 (244.7; 11.0) | 1,220.94 (1,227.17; 3.57) | 14.77 (15.90; 0.47) | 14.66 (15.45; 0.28) | 16.06 (16.81; 0.39) | 30 |
| Alternative 1 | 2,176 | 332.9 (339.0; 7.3) | 235.5 (238.4; 5.8) | 11,130.12 (11,247.29; 46.83) | 45.67 (48.79; 1.12) | 39.14 (40.34; 0.60) | 52.53 (54.14; 0.66) | 30 |
| Alternative 2 | 196 | 330.7 (339.7; 8.6) | 239.1 (247.4; 18.3) | 957.96 (976.95; 8.77) | 14.40 (15.99; 0.63) | 13.78 (14.89; 0.44) | 15.10 (15.74; 0.37) | 30 |
| Alternative 3 | 256 | 334.9 (342.9; 5.2) | 236.0 (241.3; 12.1) | 1,255.05 (1,275.99; 10.93) | 14.76 (15.45; 0.42) | 14.40 (14.85; 0.18) | 16.08 (16.74; 0.42) | 30 |
| Alternative 3 | 2,240 | 330.3 (338.7; 7.2) | 234.8 (237.5; 6.3) | 11,382.56 (11,470.34; 35.28) | 45.21 (47.70; 1.04) | 39.08 (40.36; 0.79) | 50.74 (52.18; 0.79) | 30 |
| Alternative 4 | 256 | 308.2 (316.6; 7.5) | 219.0 (223.9; 14.0) | 1,230.71 (1,296.96; 22.04) | 14.59 (15.49; 0.37) | 14.11 (15.02; 0.35) | 16.01 (16.59; 0.46) | 30 |
| Alternative 4 | 1,752 | 306.8 (313.9; 5.0) | 217.1 (220.0; 6.3) | 8,866.20 (8,968.65; 41.38) | 37.85 (38.69; 0.44) | 30.25 (31.00; 0.49) | 41.24 (43.41; 1.04) | 30 |

The three tables show the proofs that cover the most signatures in the campaign (measured).

- The fullest block holds 2,176 transactions in Alternative 1, 196 in Alternative 2, 2,240 in Alternative 3 and 1,752 in Alternative 4, that is 4,352, 392, 4,480 and 3,504 signatures.
- Those blocks are built in 11,130.12 ms, 957.96 ms, 11,382.56 ms and 8,866.20 ms.
- Their aggregate proofs have 322,600, 290,072, 321,512 and 298,456 bytes, under a third of the bound of 1 MiB.
- The fixed size of 256 transactions, 512 signatures, now fits a block of Alternatives 1, 3 and 4, and is built in 1,220.94, 1,255.05 and 1,230.71 ms. It does not fit a block of Alternative 2, whose builder includes 196.

### Results: block size and time against the number of transactions

The transfer workload at every block size (medians):

|  | Block size | Included | Block, bytes | Block gas used | Construction, ms (median) | Import, sequential, ms | Import, pipeline, ms |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 1 | 1 | 835 | 26,038 | 0.15 | 0.14 | 0.60 |
| Baseline | 16 | 16 | 3,567 | 416,608 | 0.71 | 0.76 | 0.76 |
| Baseline | 64 | 64 | 12,303 | 1,666,432 | 2.48 | 2.44 | 1.30 |
| Baseline | 128 | 128 | 23,951 | 3,332,864 | 4.82 | 4.55 | 1.82 |
| Baseline | 256 | 256 | 47,247 | 6,665,728 | 9.54 | 8.83 | 3.01 |
| Baseline | max | 7,677 | 1,397,872 | 199,893,726 | 318.15 | 270.96 | 65.95 |
| Alternative 1 | 1 | 1 | 202,302 | 56,445 | 31.89 | 8.23 | 8.78 |
| Alternative 1 | 16 | 16 | 230,582 | 903,120 | 70.56 | 9.53 | 9.78 |
| Alternative 1 | 64 | 64 | 307,414 | 3,612,408 | 178.81 | 10.95 | 11.06 |
| Alternative 1 | 128 | 128 | 329,906 | 7,224,744 | 313.04 | 12.24 | 12.02 |
| Alternative 1 | 256 | 256 | 369,358 | 14,449,512 | 637.54 | 14.23 | 14.05 |
| Alternative 1 | max | 3,541 | 1,072,402 | 199,866,465 | 8,921.97 | 64.44 | 51.24 |
| Alternative 2 | 1 | 1 | 202,654 | 519,009 | 29.27 | 8.28 | 8.87 |
| Alternative 2 | 16 | 16 | 229,717 | 8,304,144 | 73.56 | 9.42 | 9.77 |
| Alternative 2 | 64 | 64 | 304,982 | 33,216,576 | 184.63 | 11.02 | 11.02 |
| Alternative 2 | 128 | 128 | 328,562 | 66,433,152 | 333.04 | 12.04 | 12.05 |
| Alternative 2 | 256 | 256 | 366,382 | 132,866,304 | 641.68 | 14.57 | 13.71 |
| Alternative 2 | max | 385 | 372,225 | 199,818,465 | 968.14 | 16.66 | 15.41 |
| Alternative 3 | 1 | 1 | 204,062 | 55,666 | 31.74 | 8.29 | 8.83 |
| Alternative 3 | 16 | 16 | 228,214 | 890,656 | 69.85 | 9.33 | 9.71 |
| Alternative 3 | 64 | 64 | 299,350 | 3,562,552 | 177.55 | 10.87 | 11.01 |
| Alternative 3 | 128 | 128 | 320,594 | 7,125,032 | 315.61 | 11.90 | 12.03 |
| Alternative 3 | 256 | 256 | 349,166 | 14,250,088 | 618.59 | 14.25 | 13.88 |
| Alternative 3 | max | 3,591 | 847,102 | 199,891,218 | 9,296.29 | 64.45 | 52.26 |
| Alternative 4 | 1 | 1 | 202,167 | 66,878 | 28.65 | 8.25 | 8.78 |
| Alternative 4 | 16 | 16 | 226,991 | 1,070,048 | 71.49 | 9.26 | 9.67 |
| Alternative 4 | 64 | 64 | 303,039 | 4,280,120 | 179.25 | 10.84 | 10.91 |
| Alternative 4 | 128 | 128 | 323,899 | 8,560,168 | 314.30 | 11.94 | 11.86 |
| Alternative 4 | 256 | 256 | 355,384 | 17,120,360 | 609.50 | 14.37 | 13.54 |
| Alternative 4 | max | 2,989 | 805,678 | 199,893,782 | 7,612.61 | 54.41 | 40.99 |

The table shows the fixed cost of the aggregate proof (measured).

- A block with one transaction has 202,167 to 204,062 bytes, against 8,579 to 8,651 bytes at milestone 1. It is built in 28.65 to 31.89 ms and imports in 8.23 to 8.29 ms on the sequential path, against 0.22 to 0.24 ms at milestone 1.
- At 16 transactions the block is still larger than at milestone 1: 226,991 to 230,582 bytes against 126,917 to 128,069. At 64 transactions it is smaller: 299,350 to 307,414 bytes against 505,590 to 510,198. This agrees with the break-even of the standalone benchmark.
- At equal size the four alternatives are close: at 256 transactions the block has 349,166 to 369,358 bytes, is built in 609.50 to 641.68 ms and imports in 14.23 to 14.57 ms on the sequential path. They differ in how many transactions the fullest block holds.

### Milestone 1 beside milestone 2

The table puts the two milestones side by side for the fullest block of the transfer workload. Its rows are the rows of the lifecycle data (the two CSV files of section H) for the transfer workload, the block size `max`, which is the fullest block, and the default thread setting, which gives the pipeline 32 threads. The gas per transaction is the block's gas over its transactions, rounded as the campaign's summary rounds it.

| | Milestone | Transactions | Gas per transaction | Block gas used | Block, bytes | Construction, ms | Import, sequential, ms | Import, pipeline, ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | | 7,677 | 26,038 | 99.9% | 1,397,872 | 318.15 | 270.96 | 65.95 |
| Alternative 1 | 1 | 383 | 521,803 | 99.9% | 3,049,758 | 20.98 | 49.21 | 46.23 |
| Alternative 1 | 2 | 3,541 | 56,444 | 99.9% | 1,072,402 | 8,921.97 | 64.44 | 51.24 |
| Alternative 2 | 1 | 385 | 519,009 | 99.9% | 3,061,408 | 48.53 | 42.62 | 9.51 |
| Alternative 2 | 2 | 385 | 519,009 | 99.9% | 372,225 | 968.14 | 16.66 | 15.41 |
| Alternative 3 | 1 | 383 | 521,024 | 99.8% | 3,022,181 | 20.09 | 48.80 | 45.97 |
| Alternative 3 | 2 | 3,591 | 55,664 | 99.9% | 847,102 | 9,296.29 | 64.45 | 52.26 |
| Alternative 4 | 1 | 270 | 66,876 | 9.0% | 2,136,939 | 16.21 | 32.82 | 34.28 |
| Alternative 4 | 2 | 2,989 | 66,876 | 99.9% | 805,678 | 7,612.61 | 54.41 | 40.99 |

The table shows what builder-side aggregation changes for each alternative under its provisional values (measured, except where an item says otherwise).

**Capacity.**

- The fullest block holds 3,541 transactions in Alternative 1, 385 in Alternative 2, 3,591 in Alternative 3 and 2,989 in Alternative 4, against 383, 385, 383 and 270 at milestone 1 and 7,677 on the baseline.
- In Alternatives 1 and 3 the gain comes from the gas. EIP-8288's charge of 30,000 gas per declaration replaces the witness charge of 495,360 gas per distinct dependency, so a transfer adds 56,445 and 55,666 gas to the block in place of 521,805 and 521,026.
- That charge is EIP-8288's. Alternative 1's own text does not say what replaces its witness charge, and Alternative 3's text gives no gas (section E, row G).
- In Alternative 4 the gas does not change. The gain comes from the bound in bytes, which stops binding: the block carries one aggregate proof of 299,832 bytes in place of 270 witnesses, and the block gas limit becomes what stops the builder.
- In Alternative 4 a leanSPHINCS claim still pays 30,960 gas for 7,740 witness bytes that the block no longer carries (computed: 4 × 7,740).
- In Alternative 2 nothing changes. A transfer still adds 519,009 gas, of which 495,360 gas is the calldata floor of the 7,740 bytes that the block no longer carries (computed: 64 × 7,740), so the capacity stays at 385.

**Block size.**

- The fullest block has 1.023 MiB in Alternative 1, 0.355 MiB in Alternative 2, 0.808 MiB in Alternative 3 and 0.768 MiB in Alternative 4, against 2.908, 2.920, 2.882 and 2.038 MiB at milestone 1 and 1.333 MiB on the baseline.
- Per transaction the block has 303, 965, 236 and 269 bytes, against 7,961, 7,950, 7,889 and 7,912 bytes at milestone 1 and 182 bytes on the baseline.
- The aggregate proof takes 290,680 to 322,088 bytes of each of those blocks.
- Small blocks are larger than at milestone 1, as the scaling table shows: a block with one signature has about 202 to 204 KB in place of 8.6 KB.
- In Alternatives 1, 3 and 4 as implemented, a block of IStar has one form, with the proof. In Alternative 2 as implemented, a block that leaves its eligible proofs in their transactions is valid with an empty aggregate proof, so a builder could keep a small block in the form of milestone 1; the measured builder strips every eligible proof.

**Block construction.**

- Construction time is the time of the proof. The fullest block is built in 8,921.97 ms in Alternative 1, 968.14 ms in Alternative 2, 9,296.29 ms in Alternative 3 and 7,612.61 ms in Alternative 4, against 20.98, 48.53, 20.09 and 16.21 ms at milestone 1.
- The time follows the number of signatures and not the alternative: a block of 256 transactions is built in 609.50 to 641.68 ms in the four, and the fullest blocks give 386 to 398 signatures per second (computed from the table).
- Under the provisional values, the block with 385 signatures is the one that is built in about one second on this machine, and the blocks with 2,989 to 3,591 signatures take 7.6 to 9.3 s. Alternative 2's block has 385 signatures because its capacity did not grow.
- None of the four implementations bounds the signatures of a block by proving time, stops proving at a deadline, or falls back to a block with fewer signatures. In the client the proof is made inside the wait of `engine_getPayload`, and a proof that fails or exceeds its size bound fails the build. This is a liveness risk. None of the four has the mechanism, and the exposure differs under the provisional values: the proof of the fullest block takes about 1 s in Alternative 2 and 7.6 to 9.3 s in Alternatives 4, 1 and 3.
- EIP-8288 has mempool nodes aggregate once per `AGGREGATION_INTERVAL` (1,000 ms) and has the builder combine proofs with the same recursion (specification). The experiment implements no mempool aggregation, so it did not measure what that leaves to the builder.

**Block import.**

- Import is one verification of the aggregate proof on one thread, which takes 7.23 to 10.92 ms in the standalone benchmark, plus the execution of the transactions.
- Per transaction, the fullest block imports on the sequential path in 18.2 µs in Alternative 1, 43.3 µs in Alternative 2, 17.9 µs in Alternative 3 and 18.2 µs in Alternative 4, against 128.5, 110.7, 127.4 and 121.6 µs at milestone 1 and 35.3 µs on the baseline, which verifies one secp256k1 signature per transaction (computed from the table). The difference between Alternative 2 and the other three comes from the number of transactions over which one proof verification is spread, 385 against 2,989 to 3,591: at 256 transactions the four import in 14.23 to 14.57 ms, with Alternative 2 inside that range (measured).
- A block of 256 transactions imports on the sequential path in 14.23 to 14.57 ms in the four, against 28.35 to 33.23 ms at milestone 1.
- On the pipeline with 32 threads, the block of 385 transactions of Alternative 2 imports more slowly at milestone 2 (15.41 ms) than at milestone 1 (9.51 ms): milestone 1 verified its 385 signatures on every thread, and milestone 2 verifies one proof on one thread.
- The same would hold for Alternatives 1, 3 and 4 if they verified in parallel at milestone 1: their estimated 6.06 to 7.65 ms for 256 transactions (section B) are below the 13.54 to 14.05 ms measured at milestone 2 for the same block.

**Admission and mempool volume.**

- The bytes that are submitted and exchanged do not change, and neither does the volume of the pool, because the experiment has no mempool aggregation.
- Admission by RPC at the fullest block takes 173.7 µs in Alternative 2 and 163.6 µs in Alternative 4, within 2 µs of milestone 1. It takes 178.4 µs in Alternative 1 and 176.8 µs in Alternative 3, which is 15.0 and 13.8 µs less than at milestone 1; the experiment did not investigate that difference.
- The micro-benchmark of native verification gives 94.8 to 101.6 µs per signature on the milestone-2 trees, against 94.6 to 98.1 µs on the milestone-1 trees.

### How much milestone-1 code milestone 2 changes

| Milestone-1 code, from IStar | Alternatives 1 and 3 | Alternative 2 | Alternative 4 |
|---|---|---|---|
| Declaration and account opcodes | unchanged | unchanged, except the reading of a stripped frame | unchanged |
| Transaction encoding and hash | unchanged | modified: a stripped encoding | unchanged |
| Gas functions | modified: they take the fork | unchanged | unchanged |
| Pool admission, mempool form, peer messages | unchanged, except the gas checks | unchanged, except one rejection | unchanged |
| Header | one field dead, two new | one new field | unchanged |
| Block body and Engine API | witness fields dead, one new field | one new field each | same fields, new content |
| Check of signatures at import | bypassed; a proof check added | bypassed for stripped frames; a proof check added | bypassed for leanSPHINCS; a proof check added |
| Builder | modified | modified | modified |
| Left dead | block witness list, its hash, their API fields | nothing | nothing |

The table condenses the tables of the implementation notes; "dead" means code that no block of IStar reaches and that stays for the blocks of Hegotá.

- **Alternatives 1 and 3.** The declaration, the wrapper and `eth/73` are reused unchanged, and the pool is reused except for its gas checks. The gas functions gain variants that take the fork. The block's witness list, its header hash and their Engine API and RPC fields are dead from IStar, and the proof field and two header fields are new. Milestone 2 adds 1,068 production lines and deletes 97 in Alternative 1, and adds 1,069 and deletes 97 in Alternative 3 (measured by the line counter, section D).
- **Alternative 2.** Nothing of milestone 1 becomes dead, and every block-side part is new: the block field, the header field, the Engine API field, the stripped encoding, the strip-and-aggregate step of the builder, the removal of an included transaction from the pool by its signature hash, and the guest's rejection. Milestone 2 adds 1,130 production lines and deletes 51.
- **Alternative 4.** Nothing becomes dead, and the header, the Engine API, storage, the peer-to-peer messages and the pooled form need no change: no field, method, message or protocol version is added. The check of `claim_witnesses`, its decoder and the builder are modified. Milestone 2 adds 705 production lines and deletes 80.

## D. Implementation complexity

### Method

The counts are lines added and lines deleted between two trees of the client, classified by one script.

- **What a count is.** A count is the difference of two trees. Code that a branch inherited from the branch it started from and kept is counted for it, and code that it wrote and later removed is not. The branches of Alternatives 3 and 4 started from the branch of Alternative 1, and each is counted against the common base.
- **Attribution.** Each added line is attributed to its file and, in the two files that mix several responsibilities (the transaction type and the blockchain module), to the function that encloses it. Each deleted line is attributed the same way in the base tree.
- **Categories.** A line is production code, a test (a test file, or a test module inside a production file), documentation, tooling outside the client, a generated or lock file, or build configuration.
- **Components.** Production lines are split by component: transaction types, transaction validation, EVM, mempool, peer-to-peer, block format, block construction, block validation, Engine API, RPC, cryptographic integration, and smaller ones.
- **Milestone 1.** The base is the baseline plus one commit, common to the four branches, that moves the Rust toolchain from 1.93.0 to 1.97.1 and fixes the lints that the newer compiler adds. That commit is charged to no alternative. The head is the tree of milestone 1 without the harness.
- **Milestone 2.** The base is the tree of milestone 1 and the head is the tip of the branch. The harness is excluded, and so are the lines of the commit that adds the IStar fork, which a table below reports apart.
- **Recomputing.** The classification rules are tables at the top of the script, so a reader who disagrees with a rule can change it and count again.

### Lines per component

Milestone 1, lines added / deleted:

| Component | Alternative 1 | Alternative 2 | Alternative 3 | Alternative 4 |
|---|---:|---:|---:|---:|
| Block construction | +99 / -7 |  | +99 / -7 | +155 / -7 |
| Block format and commitments | +226 / -1 |  | +225 / -1 | +215 / -1 |
| Block validation | +231 / -0 |  | +231 / -0 | +476 / -0 |
| Cryptographic integration | +47 / -0 | +47 / -0 | +47 / -0 | +47 / -0 |
| EVM, opcodes and precompiles | +62 / -4 | +678 / -329 | +40 / -7 | +331 / -337 |
| Engine API | +66 / -7 |  | +66 / -7 | +67 / -7 |
| Mempool | +393 / -38 | +15 / -19 | +393 / -38 | +344 / -64 |
| Other (CLI and node wiring) | +15 / -1 | +1 / -1 | +15 / -1 |  |
| Other (blockchain.rs) | +59 / -2 | +2 / -2 | +59 / -2 | +88 / -0 |
| Other (error types) | +14 / -0 | +9 / -5 | +14 / -0 | +32 / -5 |
| Other (metrics) | +147 / -0 |  | +147 / -0 | +126 / -0 |
| Other (stateless guest) | +29 / -1 |  | +29 / -1 | +47 / -2 |
| P2P networking | +832 / -32 |  | +832 / -32 | +112 / -8 |
| RPC (submission and queries) | +35 / -1 |  | +35 / -1 | +49 / -18 |
| Transaction types and serialization | +302 / -14 | +182 / -178 | +319 / -23 | +481 / -232 |
| Transaction validation | +77 / -3 | +57 / -54 | +38 / -0 | +90 / -36 |
| **Production code, total** | **+2,634 / -111** | **+991 / -588** | **+2,589 / -120** | **+2,660 / -717** |
| Tests | +2,500 / -1 | +2,059 / -1,101 | +2,569 / -23 | +5,408 / -1,266 |
| Documentation | +383 / -0 | +110 / -101 | +402 / -0 | +1,150 / -116 |
| Tooling | +575 / -0 | +8 / -35 | +554 / -0 | +569 / -30 |
| Generated or lock | +110 / -0 | +39 / -0 | +110 / -0 | +59 / -2 |
| Build configuration | +9 / -1 | +13 / -1 | +9 / -1 | +15 / -1 |

The table shows where each alternative puts its code at milestone 1 (measured by the line counter).

- **Totals.** Alternative 1 adds 2,634 production lines and deletes 111, Alternative 2 adds 991 and deletes 588, Alternative 3 adds 2,589 and deletes 120, and Alternative 4 adds 2,660 and deletes 717.
- **Alternative 2.** Its cells are empty for block construction, block format, block validation, the Engine API, peer-to-peer networking, RPC, metrics and the stateless guest. Its lines are in the EVM (+678 / -329) and in the transaction type (+182 / -178).
- **Alternatives 1 and 3.** The largest components are peer-to-peer networking (+832 / -32), which is the provisional protocol version for wrappers, and the mempool (+393 / -38), which holds the wrapper. The two alternatives differ in the components of the transaction and of the EVM, where the declaration is, and by one line elsewhere.
- **Alternative 4.** Its lines are in the transaction type (+481 / -232), block validation (+476), the mempool (+344 / -64) and the EVM (+331 / -337). Its peer-to-peer component has +112 / -8 lines, because the witnesses travel over the existing messages.
- **Shared.** The cryptographic integration is the same 47 lines in the four.
- **Tests.** Alternative 4 has the most test lines (+5,408 / -1,266), against +2,500, +2,059 and +2,569 added lines for Alternatives 1, 2 and 3.

Milestone 2, lines added / deleted over the tree of milestone 1:

| Component | Alternative 1 | Alternative 2 | Alternative 3 | Alternative 4 |
|---|---:|---:|---:|---:|
| Block construction | +167 / -21 | +103 / -6 | +167 / -21 | +229 / -38 |
| Block format and commitments | +253 / -7 | +168 / -1 | +253 / -7 | +80 / -14 |
| Block validation | +156 / -3 | +182 / -2 | +157 / -3 | +165 / -22 |
| Cryptographic integration | +150 / -0 | +150 / -0 | +150 / -0 | +150 / -0 |
| EVM, opcodes and precompiles | +61 / -21 | +36 / -4 | +61 / -21 |  |
| Engine API | +105 / -16 | +38 / -2 | +105 / -16 |  |
| Mempool | +18 / -8 | +36 / -0 | +18 / -8 |  |
| Other (blockchain.rs) | +1 / -0 | +13 / -0 | +1 / -0 |  |
| Other (error types) | +10 / -0 | +16 / -0 | +10 / -0 | +4 / -0 |
| Other (stateless guest) | +1 / -0 | +48 / -4 | +1 / -0 |  |
| RPC (submission and queries) | +43 / -5 | +17 / -2 | +43 / -5 | +2 / -1 |
| Transaction types and serialization | +45 / -4 | +320 / -30 | +47 / -4 | +75 / -5 |
| Transaction validation | +58 / -12 | +3 / -0 | +56 / -12 |  |
| **Production code, total** | **+1,068 / -97** | **+1,130 / -51** | **+1,069 / -97** | **+705 / -80** |
| Tests | +2,632 / -0 | +3,615 / -0 | +2,671 / -0 | +3,057 / -15 |
| Documentation | +131 / -9 | +211 / -1 | +138 / -12 | +266 / -6 |
| Tooling | +7 / -0 | +5 / -0 | +7 / -0 | +4 / -2 |
| Generated or lock | +402 / -0 | +402 / -0 | +402 / -0 | +402 / -0 |
| Build configuration | +6 / -1 | +6 / -1 | +6 / -1 | +12 / -4 |

The table shows what the aggregated block costs on top of milestone 1 (measured by the line counter).

- **Totals.** Alternative 1 adds 1,068 production lines and deletes 97, Alternative 2 adds 1,130 and deletes 51, Alternative 3 adds 1,069 and deletes 97, and Alternative 4 adds 705 and deletes 80.
- **Alternative 2.** This is where its block-side components appear: block construction (+103 / -6), block format (+168 / -1), block validation (+182 / -2) and the Engine API (+38 / -2). The transaction type takes +320 / -30 lines for the stripped encoding.
- **Alternatives 1 and 3.** The lines are in the block format (+253 / -7), block construction (+167 / -21), block validation (+156 / -3 and +157 / -3) and the Engine API (+105 / -16), and in the gas functions.
- **Alternative 4.** Its cells are empty for the EVM, the Engine API, the mempool and transaction validation, and its block format takes +80 / -14 lines.
- **Shared.** The aggregation module is the same 150 lines in the four, and the lock files grow by the same 402 lines.

The commit that adds the IStar fork, which belongs to the client and not to a proposal:

| | Alternative 1 | Alternative 2 | Alternative 3 | Alternative 4 |
|---|---:|---:|---:|---:|
| Production code | +22 / -4 | +23 / -4 | +22 / -4 | +24 / -4 |
| Tests | +162 / -1 | +162 / -0 | +162 / -1 | +198 / -0 |

The table shows that the fork costs about the same 22 to 24 production lines on every branch (measured by the line counter).

Production code over both milestones (computed: the sums of the totals of the two tables above):

| | Alternative 1 | Alternative 2 | Alternative 3 | Alternative 4 |
|---|---:|---:|---:|---:|
| Lines added | 3,702 | 2,121 | 3,658 | 3,365 |
| Lines deleted | 208 | 639 | 217 | 797 |
| Lines added plus deleted | 3,910 | 2,760 | 3,875 | 4,162 |

The table gives the totals (computed).

- Alternative 2 is the smallest in lines added and in lines added plus deleted.
- Alternative 1 is the largest in lines added: it adds 44 lines more than Alternative 3 and 337 more than Alternative 4.
- Alternative 4 deletes the most lines and is the largest in lines added plus deleted.

### The consensus client

Each change of the execution payload was implemented in one consensus client, with its tests. The counts are that client's own lines against its base.

| Change of the consensus client | Files and lines | Production | Tests |
|---|---|---|---|
| Alternatives 1 and 3, milestone 1: a list of witnesses | 28 files, +1317 -34 | +523 -26 | +698 -6 |
| Alternative 2, milestone 1 | none | | |
| Alternative 4, milestone 1: one opaque byte list | 28 files, +1285 -35 | +493 -27 | +688 -6 |
| Alternatives 1 and 3, milestone 2: a proof field replaces the list | 27 files, +1015 -187 | +351 -140 | +596 -37 |
| Alternative 2, milestone 2: a proof field, its first | 26 files, +1279 -29 | +490 -25 | +687 -2 |
| Alternative 4, milestone 2 | none | | |
| Decoding of the payload by epoch | 23 files, +657 -140 | +405 -88 | +241 -52 |

The table shows how many times each alternative changes the payload, and what one change costs in this client (measured by line count, on one consensus client).

- **What the client has to know.** For the witness list of Alternatives 1 and 3 it checks the length of each item on gossip and does not parse it. For Alternative 4 it carries one opaque byte list of at most 2,097,152 bytes, which it never parses. For the proof of Alternatives 1, 2 and 3 at milestone 2 it carries one opaque byte list of at most 1,048,576 bytes. For Alternative 4 at milestone 2 it changes nothing, because it never reads the version byte.
- **The rule adopted for the last row.** This client had no machinery to decode a payload by fork. The commit that adds it changes no container, and it is charged to no alternative: a client that has such machinery decodes every changed container as the type of its fork, whether a field is appended, replaced or removed. In this client, however, the milestone-2 change of Alternatives 1 and 3 is the only one that could not be made without it, and with it that change is 40 files, +1641 -296. Alternative 2's appended field avoided it because an appended field lengthens the fixed part of the container, which lets this client tell the containers apart by their bytes, a shortcut that a client with fork machinery would not use.
- **Cost per change.** With that commit apart, replacing a field (+1015 -187) costs about what appending one costs in a variant that was built for comparison (+1032 -173).
- **Number of changes.** What differs between the alternatives is how many payload changes each needs: Alternatives 1 and 3 need one at each milestone, Alternative 2 needs one at milestone 2, and Alternative 4 needs one at milestone 1.
- **Alternative 2 at milestone 2.** Its count is larger than that of Alternative 1's milestone 2 because it also builds the encoding of an optional field, which Alternative 1 has from milestone 1.
- **Tests.** The client's test suite passes on the head of each branch (4,011, 4,027 and 4,010 tests on the branches of Alternative 4, of Alternatives 1 and 3, and of Alternative 2), and so do the consensus-spec fixtures (7,493 mainnet and 49,577 minimal cases). No branch was run against its execution client on a network.

### Architecture

The line counts follow from where each proposal puts the signature and its verification.

- **Alternative 2** verifies a signature as the execution of a frame. Its milestone 1 therefore lives in the transaction type and in the EVM, and no component that handles a block changes: not the block, the Engine API, the peer-to-peer protocol or the consensus client. It pays for the block at milestone 2, where the block field, the header field, the Engine API field, the stripped encoding and the consensus-layer field arrive together.
- **Alternatives 1 and 3** keep the signature outside the transaction from the start. Their milestone 1 therefore carries a wrapper through the mempool, a peer-to-peer protocol version for it, a list in the block with its header commitment, and the fields of the Engine API and of the consensus layer. Their milestone 2 replaces the block-side parts and changes the gas functions.
- **Alternative 4** rewrites the transaction type, with the claims inside `tx_body` and no signature list, and moves verification out of the EVM, to verifiers that the node evaluates natively and to `HASCLAIM`. These are where its deleted lines are. Its witnesses travel in the pooled form over the existing messages. Its milestone 2 is the smallest of the four, because the block field, the header field, the Engine API field and the consensus-layer field already exist and carry opaque bytes.

### Dependencies

The four alternatives add the same external dependency, the leanVM library at one revision: its leanSPHINCS verification at milestone 1, and its recursive aggregation at milestone 2, behind a build feature. The lock files grow by 110 lines in Alternatives 1 and 3, 39 in Alternative 2 and 59 in Alternative 4 at milestone 1, and by 402 lines in each at milestone 2 (measured by the line counter). The four branches build with Rust 1.97.1.

## E. Transition from milestone 1 to milestone 2

This section reads the texts for what happens to a deployment of milestone 1 when milestone 2 activates at IStar. Each cell of the matrix carries a tag: **specified** means that the text says it, **follows** that it derives from the cited rules, and **open** that the text does not determine it. No text specifies milestone 2 normatively: statements about a later aggregation upgrade sit in Motivation or Rationale sections, or describe what a future upgrade can do, and they are counted as "specified" here. Under a rule that counted normative text only, most of those cells would read "follows" or "open" for all four alternatives. Alternatives 1 and 3 point to EIP-8288 for the upgrade, and Alternatives 2 and 4 describe a path of their own.

### Transition matrix

| # | Question | Alternative 1 | Alternative 2 | Alternative 3 | Alternative 4 |
|---|---|---|---|---|---|
| 1 | Transaction format | Unchanged in mempool and block. **specified** | Mempool form unchanged; block form stripped, encoding undefined. **open** | Unchanged; the entry's `signature` is empty from the start. **specified** | `tx_body` unchanged in mempool and block. **specified** |
| 2 | Transaction hash | Unchanged; it never covers witnesses. **specified** | Covers proof bytes; hash of a stripped transaction undefined. **open** | Unchanged; no signature bytes in the transaction. **follows** | Unchanged and identical in mempool and block. **specified** |
| 3 | Signing hash | Unchanged. **specified** | Unchanged; proofs are always elided. **specified** | Unchanged. **specified** | Unchanged. **specified** |
| 4 | Milestone 1 signatures, pending transactions | Stay valid. **follows** | Stay valid. **follows** | Not determined; the note defines no milestone 1. **open** | Stay valid. **follows** |
| 5 | Wallets and signers | No change. **follows** | Same output; tracking by hash depends on row 2. **follows** | No change if milestone 1 uses EIP-8288's mode 0 wrapper. **open** | No change. **follows** |
| 6 | Account bytecode | Keeps working (`FRAMEPARAM`, `FRAMEDATACOPY`). **specified** | Keeps working (`PROOFPARAM`). **follows** | Keeps working once the signer parameter is defined. **open** | Keeps working (`HASCLAIM`). **specified** |
| 7 | Re-migration, stored state | None. **follows** | None. **follows** | None once row 6 is settled. **follows** | None. **follows** |
| 8 | Opcodes, precompiles | No change. **follows** | No change; the leanSPHINCS precompile stays callable. **follows** | No change at milestone 2; its opcode changes come earlier. **follows** | No change; the verifiers are not precompiles. **specified** |
| 9 | Transport of the signatures | Wrapper kept; the block witness list gives way to a proof. **follows** | Mempool unchanged; block home of the aggregate undefined. **open** | EIP-8288's wrapper and proof; block form before aggregation undefined. **open** | Pooled form kept; `claim_witnesses` gets a new version byte. **specified** |
| 10 | Engine API, consensus layer | Second change: a new proof field, two header fields. **follows** | First change of both layers; fields undefined. **open** | EIP-8288's proof field and header fields. **follows** | No structural change; same opaque field and header hash. **follows** |
| 11 | Removing raw signatures | Yes; the aggregate replaces the block witnesses; nothing EVM-readable. **specified** | Yes unless readable or contract-verified; length and digest stay. **specified** | Never in the transaction; the aggregate replaces wrapper signatures. **specified** | Yes; the aggregate goes inside `claim_witnesses`; nothing EVM-readable. **specified** |
| 12 | Milestone 1 work discarded | Block witness list, header hash, payload fields, per-witness check. **follows** | Nothing removed; every block-side part is new. **follows** | Not determined. **open** | Raw leanSPHINCS block entries and their per-witness check. **follows** |
| G | Gas after aggregation | Successor of the witness charge not stated. **open** | Charge unchanged; proof still priced by length. **specified** | Not stated. **open** | Witnesses "can later be discounted"; no rule. **open** |

**(as implemented)** Where a text is silent, the experiment chose as follows. In all four, the proof's statement is a list of `(public key, message)` pairs that an importing node rebuilds from the block, and a proof longer than 1 MiB is invalid.

- **Alternative 1 (as implemented):** EIP-8288's block: `dependency_proof` replaces `dependency_witnesses`, and `dependency_proof_hash` and `block_deps_hash` replace `dependency_witnesses_hash`; `DEPS_HASH` is Keccak-256; `dependency_proof_gas` (30,000 per declared triple) replaces `LEANSPHINCS_WITNESS_GAS`.
- **Alternative 2 (as implemented):** in a block, a leanSPHINCS proof frame with both proof flags clear may carry the RLP list `[claim, proof_length]` as its `data`, and the proof covers the claims of such frames; the transaction hash is that of the encoding in the block, so it differs from the hash in the mempool; the block carries `aggregate_proof`, the header `aggregate_proof_hash`, and the Engine API `aggregateProof`; gas is unchanged.
- **Alternative 3 (as implemented):** the same block as Alternative 1, with dependencies and `dependency_proof_gas` counted per `LEANSPHINCS` entry.
- **Alternative 4 (as implemented):** `claim_witnesses` is `0x01 || rlp([aggregate_proof, [witness, ...]])`; version `0x00` is not accepted from IStar; gas is unchanged.

### Transition tests

Each implementation has a test that takes one account across the fork (measured by test). The chain starts at Hegotá and reaches IStar at its second block. The account authorizes a transaction that a Hegotá block includes. It then signs a second transaction, which enters the pool while the head of the chain is still a Hegotá block, and the first IStar block includes it. The test asserts that the account's code hash and storage root are the same at the genesis block and after each of the two blocks. Other nodes then import the two blocks on both import paths.

| | Alternative 1 | Alternative 2 | Alternative 3 | Alternative 4 |
|---|---:|---:|---:|---:|
| Gas of the transaction in the Hegotá block | 519,153 | 513,009 | 515,534 | 60,878 |
| Gas of the transaction signed before the fork, in the IStar block | 53,793 | 513,009 | 50,174 | 60,878 |
| Its hash in the pool and in the block | same | different | same | same |
| Code hash and storage root of the account | unchanged | unchanged | unchanged | unchanged |

The table shows that the same account, with the same code and the same key, authorizes transactions on both sides of the fork in the four alternatives, and that a transaction signed and pooled before the fork is included after it.

- **Gas.** In Alternatives 1 and 3 the second transaction pays 465,360 gas less than the first, which is the witness charge less the proof charge (495,360 − 30,000). It was signed before the price changed. In Alternatives 2 and 4 the two transactions pay the same.
- **Transaction hash.** In Alternatives 1, 3 and 4 the test asserts that the transaction has the same hash in the pool and in the block. In Alternative 2 it asserts that the two hashes differ: the block carries the stripped encoding, the node indexes the transaction by the hash of that encoding, and the hash that the pool returned names no transaction after inclusion. The pool removes the included transaction by its sender and its signature hash.
- **Signature.** In Alternatives 1, 3 and 4 the test asserts that the pool holds, before the IStar block is built, the signature that was made before the fork, and the block's aggregate proof covers it.
- **Block sizes.** A block with one transfer has 8,651, 8,605, 8,579 and 8,606 bytes at Hegotá and 202,302, 202,654, 204,062 and 202,167 bytes at IStar, in Alternatives 1 to 4 (measured by the harness, section C). In the test of Alternative 2 the transaction has 7,947 bytes with its proof and 208 bytes stripped, and the IStar block has 897 bytes plus an aggregate proof of 202,232 bytes.
- **Scope of the numbers.** The transactions of these tests are each implementation's own, not the workloads of the harness, so their gas differs from the gas of sections B and C.

### Justification of each row

**1. Transaction format.** Alternative 1 declares triples in a proof frame (`alt1-eip-8504.md:61`), and an aggregate replaces the witnesses "without changing transactions or accounts" (`alt1-eip-8504.md:16`). Alternative 2 keeps the proof in `frame.data` (`alt2-eip-8141.md:202-206`); a later EIP may strip it, and the stripped frame "keeps its elided form" (`alt2-eip-8141.md:1266`), which exists only as a hash preimage (`alt2-eip-8141.md:306-320`). Alternative 3's entry "can't be filled and stripped later" (`alt3-signature-list.md:13`). Alternative 4's `tx_body` carries no witness bytes (`alt4-eip-8141.md:90`), and the upgrade leaves it unchanged (`alt4-eip-8141.md:443`).

**2. Transaction hash.** Alternative 1 states that a dependency transaction's hash "does not cover its witnesses" (`alt1-eip-8504.md:515`). Alternative 2 defines no transaction hash; replacing a proof "changes the transaction hash" (`alt2-eip-8141.md:1623`), so the hash covers proof bytes, and the text does not say whether a stripped transaction keeps its hash. Alternative 3 does not mention the hash, but its entry's `signature` is always empty (`alt3-signature-list.md:13`), so the payload (`eip-8141.md:69`) has the same bytes everywhere. In Alternative 4 `compute_tx_hash` covers `tx_body` alone (`alt4-eip-8141.md:353-360`).

**3. Signing hash.** No text changes it. In Alternative 1 it covers the frame's data (`alt1-eip-8504.md:144`), which aggregation does not change (`alt1-eip-8504.md:28`). In Alternative 2 every proof is replaced by its length, plus its digest when committed, stripped or not (`alt2-eip-8141.md:304-320`). In Alternative 3 the current rule "already works for both new schemes" (`alt3-signature-list.md:38`). In Alternative 4 it covers `tx_body` without elision (`alt4-eip-8141.md:356-360`).

**4. Milestone 1 signatures and pending transactions.** Alternative 1 states that its scheme "is the leanSPHINCS definition an aggregate proof verifies" (`alt1-eip-8504.md:32`), and a signed `limits.execution` (`alt1-eip-8504.md:96`) satisfies EIP-8288's rule, which also sets `3000` per triple (`eip-8288.md:81`). In Alternative 2 the signed hash is unchanged, and a valid leanSPHINCS proof frame without the read flag meets the stripping conditions that concern the frame (`alt2-eip-8141.md:1266`). Alternative 3 describes only the aggregated design (`alt3-signature-list.md:16`), so the text does not say what a pending transaction of milestone 1 is. In Alternative 4 a protocol-verifier claim signs `gas_limit = 0` and `witness_len = 0` (`alt4-eip-8141.md:116-117`), so nothing signed depends on the change.

**5. Wallets and signers.** In Alternative 1 the submitted form `FRAME_TX_TYPE || rlp([tx_payload_body, witnesses])` stays (`alt1-eip-8504.md:266-270`), and in Alternative 4 the pooled form stays (`alt4-eip-8141.md:1309`). In Alternative 2 the wallet still sends the proof inside the transaction, and following a transaction by its hash depends on row 2. In Alternative 3 the wallet sends the signature "in a wrapper" (`alt3-signature-list.md:22`), which is EIP-8288's mode 0 if the note inherits it (`eip-8288.md:315`).

**6. Account bytecode.** In Alternative 1 accounts read the frame with `FRAMEPARAM` and `FRAMEDATACOPY` (`alt1-eip-8504.md:154-160`), which aggregation does not change (`alt1-eip-8504.md:28`). In Alternative 2 `PROOFPARAM` returns the claim and never proof bytes (`alt2-eip-8141.md:879-894`), and the data length that other frames observe is retained (`alt2-eip-8141.md:1264`). In Alternative 3 the `VERIFY` frame checks an entry's signer (`alt3-signature-list.md:22`), but EIP-8141's `SIGPARAM` returns an address (`eip-8141.md:890-895`), and "a `SIGPARAM` param for the raw 32-byte signer" is left to EIP-8288 and leanPCS (`alt3-signature-list.md:42`), which define none. In Alternative 4 the upgrade does not "need to modify `tx_body`, `tx_hash`, `HASCLAIM`, or deployed smart accounts" (`alt4-eip-8141.md:1389`).

**7. Re-migration and stored state.** No text changes the declaration that account code reads (rows 1 and 6), so no account migrates again and no stored key changes. For Alternative 3 this holds once row 6 is settled.

**8. Opcodes and precompiles.** Alternative 1 "introduces no new instruction" (`alt1-eip-8504.md:154`) and adds no precompile. Alternative 2's verifier precompiles are callable by EVM code (`alt2-eip-8141.md:238`), and its Aggregation rationale removes none. The changes that Alternative 3 asks of `SIGPARAM`, `SIGDATACOPY` and `ARBITRARY` (`alt3-signature-list.md:40-42`) belong to the first deployment or to leanPCS. Alternative 4's verifiers "are **not** callable EVM precompiles" (`alt4-eip-8141.md:269`), and `HASCLAIM` is unchanged (`alt4-eip-8141.md:1389`).

**9. Transport of the signatures.** In Alternative 1 the mode 0 wrapper stays (`alt1-eip-8504.md:241-250`), and `dependency_witnesses` and its header hash (`alt1-eip-8504.md:330-356`) give way to EIP-8288's `dependency_proof`, kept outside the header and the body (`eip-8288.md:167`); the text does not say whether the milestone 1 fields are removed or left empty. Alternative 2 uses ordinary gossip without a wrapper (`alt2-eip-8141.md:1172-1174`) and gives the aggregate no place in the block. In Alternative 3 the signature "only ever travels in the 8288 wrapper" (`alt3-signature-list.md:13`), and wrapper and proof stay as EIP-8288 has them (`alt3-signature-list.md:16`), so no block form before aggregation is addressed. In Alternative 4 `claim_witnesses` takes "a new version byte (for example, `0x01`)" for one recursive STARK plus the other verifiers' raw witnesses (`alt4-eip-8141.md:443`); its encoding is not defined.

**10. Engine API and consensus layer.** Alternative 1 adds `dependencyWitnesses` and a consensus-layer list at milestone 1 (`alt1-eip-8504.md:381-413`), and EIP-8288 adds `dependencyProof`, a `ByteList[MAX_DEPENDENCY_PROOF_BYTES]` and two header fields (`eip-8288.md:144-153`, `eip-8288.md:239-267`), so both layers change twice. Alternative 2 has no Engine API or consensus-layer section; milestone 2 is its first change of both layers, and it is not specified. Alternative 3 inherits EIP-8288's fields (`alt3-signature-list.md:16`). In Alternative 4 the consensus layer "does not parse or verify" the opaque `ByteList`, and the header hashes its bytes (`alt4-eip-8141.md:427-430`), so a version byte changes no container and no header layout.

**11. Removing raw signatures.** In Alternative 1 an aggregate can "replace the per-signature witnesses" (`alt1-eip-8504.md:16`), and the EVM reads only the triples (`alt1-eip-8504.md:154-160`); EIP-8288 lets the proof itself be pruned later (`eip-8288.md:267-275`). In Alternative 2 a proof can leave if `PROOF_READ_FLAG` is clear and "its length and any committed digest are retained" (`alt2-eip-8141.md:1264`); a readable proof "stays in the transaction", as does a contract verifier's proof "while validators execute the contract" (`alt2-eip-8141.md:1268`), and a proof that another frame passes to its verifier by an ordinary call is one "which no aggregate can stand in for" (`alt2-eip-8141.md:1246`). In Alternative 3 no signature bytes "ever land in the transaction" (`alt3-signature-list.md:22`). In Alternative 4 raw witness bytes "are never readable by `tx.frames`" (`alt4-eip-8141.md:265`), nodes MAY prune historical `claim_witnesses` (`alt4-eip-8141.md:1321`), and custom verifiers' witnesses stay raw (`alt4-eip-8141.md:1391`).

**12. Milestone 1 work discarded.** In Alternative 1 the body list, the header field, `dependencyWitnesses`, the consensus-layer list with its limits (`alt1-eip-8504.md:428-436`) and the per-witness block check (`alt1-eip-8504.md:363-370`) are replaced. In Alternative 2 nothing on the block side exists to remove; milestone 2 replaces the execution of the proof frames that it strips. Alternative 3 defines no block form for milestone 1, so the text does not say. In Alternative 4 the raw leanSPHINCS entries of version `0x00` and their check are replaced (`alt4-eip-8141.md:435-441`).

**G. Gas after aggregation.** In all four the payer signs `max_fee` and the frame limits, and `max_gas` is derived (`eip-8141.md:562-581`, `alt2-eip-8141.md:541-560`, `alt4-eip-8141.md:696-715`), so a change of price breaks no signature but changes the `max_gas` of transactions already signed. Alternative 1 charges `3000` per declared triple and `495360` per distinct dependency (`alt1-eip-8504.md:446-456`), and does not say what replaces the second charge; EIP-8288 charges `30000` per declared triple (`eip-8288.md:433-436`), so a transaction that declares one dependency 17 times or more would pay more after the change (derived). In Alternative 2 "neither the canonical signature hash nor the payer's charge changes" (`alt2-eip-8141.md:1266`): the proof stays priced by its length (`alt2-eip-8141.md:508-532`), and the frame's limit is charged in full (`alt2-eip-8141.md:218`). In Alternative 3 the gas "lives in 8288 and leanPCS" (`alt3-signature-list.md:42`), but EIP-8288 defines it through the frames that the note drops (`eip-8288.md:419-436`), and EIP-8141's `signature_gas` rejects unknown schemes (`eip-8141.md:490-497`). Alternative 4 charges `13200` plus `4` gas per witness byte (`alt4-eip-8141.md:627-633`); its witnesses "can later be discounted when replaced by an aggregate proof" (`alt4-eip-8141.md:699`), and the text gives no rule.

### What the texts leave open or get wrong

Each line names the alternative or document that it concerns. "Derived" marks a consequence that no text states.

- **Alternative 1, with EIP-8288.** The text does not say what becomes of its block fields, its consensus-layer list and `dependency_witness_cost` under aggregation (`alt1-eip-8504.md:31`); EIP-8288 charges per declared triple (`eip-8288.md:433-436`), and Alternative 1 per distinct dependency (`alt1-eip-8504.md:450-458`).
- **Alternative 1.** The `eth` messages that carry wrappers are not defined (`alt1-eip-8504.md:290`).
- **Alternatives 1, 2 and 4, EIP-8288.** Alternative 1 pins one EthLib commit (`alt1-eip-8504.md:168-183`), Alternatives 2 and 4 pin another (`alt2-eip-8141.md:286`, `alt4-eip-8141.md:319`), and EIP-8288 pins none, so no text fixes which parameter set the aggregate verifies; Alternative 1's Motivation says that it is its own (`alt1-eip-8504.md:32`).
- **EIP-8141, Alternatives 1 and 3.** Derived: without elided signature bytes, the signature hash has the preimage of the EIP-2718 transaction hash (`eip-8141.md:253-258`); Alternative 4 separates the two with a domain byte (`alt4-eip-8141.md:350-360`).
- **Alternative 2.** Neither a transaction hash nor a stripped encoding is defined: replacing a proof changes the transaction hash (`alt2-eip-8141.md:1623`), yet stripping is said to change nothing signed (`alt2-eip-8141.md:1266`); the aggregate's block, Engine API and consensus-layer fields are left to a later EIP.
- **Alternatives 1 and 2, EIP-8288.** A frame of mode `4` only declares in Alternative 1 and EIP-8288 (`alt1-eip-8504.md:45`, `eip-8288.md:37`) and carries its proof in Alternative 2 (`alt2-eip-8141.md:115`), whose Aggregation rationale relies on EIP-8288.
- **Alternative 2.** A committed proof can leave only if the aggregate shows that it hashes to the signed digest (`alt2-eip-8141.md:1207`); EIP-8288's public statement is the dependency digest alone (`eip-8288.md:159-174`).
- **Alternative 2.** The stripping conditions (`alt2-eip-8141.md:1266`) do not say whether the verifier's cost includes the access charge, whether every eligible proof must be stripped, how a repeated claim is proved, or whether a stripped frame's verifier counts as accessed.
- **Alternative 3.** The note describes no stage without aggregation, and its "single STARK in the header" (`alt3-signature-list.md:16`) differs from EIP-8288, which keeps the proof outside the header and the body (`eip-8288.md:167`).
- **Alternative 3.** It leaves the signer parameter, the wrapper and the gas to EIP-8288 and leanPCS (`alt3-signature-list.md:42`), which define no such parameter and define dependencies, gas and limits through the frame mode that the note drops (`eip-8288.md:96-100`, `leanpcs-draft.md:77-84`).
- **Alternative 3.** The note states neither the value of an explicit `msg` on a `PCS` entry (`alt3-signature-list.md:14`, `eip-8141.md:224-228`) nor when its rule changes for `SIGDATACOPY` and `ARBITRARY` take effect (`alt3-signature-list.md:40-42`).
- **Alternative 4.** It writes EIP-8288's triple as `(scheme, verification_key_hash, data_hash)` (`alt4-eip-8141.md:1385`) and sorts by address, key, then message (`alt4-eip-8141.md:370-397`); EIP-8288 sorts `(scheme, data_hash, verification_key_hash)` (`eip-8288.md:96-118`), so `get_deps_hash` needs a projection.
- **Alternative 4.** It claims EIP-8288 compatibility with the aggregate inside `claim_witnesses` under one header hash (`alt4-eip-8141.md:427-443`); EIP-8288 requires two header fields and a separate proof of at most 1 MiB (`eip-8288.md:144-167`, `eip-8288.md:230`), and under one hash the proof and the raw witnesses are pruned together.
- **Alternative 4.** For version `0x01` the text gives no encoding, no discount rule (`alt4-eip-8141.md:699`) and no fate for version `0x00`, and it does not say whether a proof counts toward `MAX_BLOCK_WITNESS_BYTES` or `claim_witnesses` toward EIP-7934 (`alt4-eip-8141.md:1321`).
- **Alternative 4.** The text does not order the verification of dependencies (`alt4-eip-8141.md:441`) against the gas rules, before which a custom claim's `gas_limit` is bounded only by `2**64` (`alt4-eip-8141.md:219`), nor does it say whether a custom verifier enters the block-level access list (`alt4-eip-8141.md:271`).
- **Alternative 4.** Derived: the calldata floor and `TX_MAX_GAS_LIMIT` keep one transaction's custom witnesses under 262,144 bytes, so `MAX_CLAIM_WITNESS_BYTES` cannot bind; nothing bounds the pooled form as a whole.
- **EIP-8288.** `AGGREGATED_VK`, `DEPS_HASH` and the reference implementation are undefined (`eip-8288.md:43-44`, `eip-8288.md:568`), and no peer-to-peer message lets a syncing node obtain the proof (`eip-8288.md:167`).
- **EIP-8288.** `dependency_proof_gas` is added to the intrinsic gas (`eip-8288.md:436`); the text does not say whether it also enters `calldata_floor_gas`, without which a transaction bound by the floor would not pay it.
- **EIP-8288.** A node broadcasts one wrapper "containing all currently active transactions" per interval (`eip-8288.md:313`), while `MAX_LEANSIG_DEPS_PER_WRAPPER = 16` also binds mode 1 wrappers (`eip-8288.md:309`).
- **EIP-8288, as implemented.** The experiment's aggregation backend verifies a proof against the list of claims, not against a digest, so `block_deps_hash` is checked beside the proof, and the check without the transactions (`eip-8288.md:460`) is not available.
- **leanPCS draft.** It refers to `recursive_stark_gas(tx)` and sets `get_deps_hash` to `keccak256` (`leanpcs-draft.md:81-84`), whereas EIP-8288 has `dependency_proof_gas` (`eip-8288.md:433`) and the circuit's hash (`eip-8288.md:165`, `eip-8288.md:577`); PCS version `1` and the gas are unfinished (`leanpcs-draft.md:26-29`, `leanpcs-draft.md:64`).
- **leanPCS draft, Alternative 1.** The draft replaces the 96-byte triple because EIP-8288 "is not yet deployed" (`leanpcs-draft.md:157`); after milestone 1 under Alternative 1 that layout is deployed (`alt1-eip-8504.md:65-69`).
- **leanPCS draft, Alternative 1.** The draft says that dependency verification frames "come after the validation prefix" (`leanpcs-draft.md:100`); Alternative 1 lets a proof frame appear "at any position" (`alt1-eip-8504.md:317-320`).

## F. Extensibility: leanPCS, mempool aggregation, EIP-8288

This section is specification-level only: it reads the texts against three later items of the roadmap, and nothing in it was implemented or measured. **needs additions** means that the item can be added without changing a format, a field or a rule that is live after milestones 1 and 2; **needs changes to deployed things** means that something live is replaced or restricted; **not determined** means that the texts do not settle how the item would be expressed.

### Roadmap matrix

| Roadmap item | Alternative 1 | Alternative 2 | Alternative 3 | Alternative 4 |
|---|---|---|---|---|
| leanPCS | **needs changes to deployed things**: the draft replaces the 96-byte triple and restricts `SIGDATACOPY` | **needs additions**: readable proof frames give the place; declaration, wrapper and gas undefined | **needs additions**: both uses sketched with a `PCS` entry; EIP-8141's opcode rules must change | **needs additions** for application proofs; **not determined** for a proof that is the signature |
| Mempool aggregation | **needs additions**: wrapper mode 1 and wrappers of several transactions; hashes unaffected | **not determined**: proofs must be stripped between hops; hash rule and wrapper undefined | **needs additions**: assumes EIP-8288's wrapper; its dependency rules must be restated | **needs additions**: a new wrapper version or a wrapper of several transactions; hashes unaffected |
| EIP-8288 | **needs changes to deployed things**: the frame fits as is; block fields and witness gas are replaced | **not determined**: claims map; mode `4` collides; fields and gas unspecified | **needs additions**: keeps wrapper and proof; replaces the frame mode, rules unspecified | **needs additions** on its own path, which replaces EIP-8288's frame mode, header fields and proof field |

### Justification of each row

**leanPCS.** The draft is written against EIP-8288's dependency verification frame and EIP-8141's signature list (`leanpcs-draft.md:77-86`). It has two uses: a proof that is the transaction's signature, and a proof that an application uses while another signature approves the transaction.

- **Alternative 1** keeps the signature list, so both uses can be expressed as drafted: the first with `ARBITRARY` entries (`eip-8141.md:250-259`) that a `PCS_SIG_SCHEME || s` frame names, the second with a `PCS_SCHEME` frame (`leanpcs-draft.md:78-79`). It would have to admit the new frame forms (`alt1-eip-8504.md:80-96`), `pcs_gas` and mode 1 wrappers (`leanpcs-draft.md:83-84`). The draft, however, replaces the triple with `scheme || payload` (`leanpcs-draft.md:68-79`), which accounts deployed under Alternative 1 do not parse, and its `SIGDATACOPY` rule (`leanpcs-draft.md:86`) restricts a live instruction.
- **Alternative 2** has no signature list and no `SIGDATACOPY`, so the draft would have to be rewritten. Readable proof frames take the place of the entries: their bytes are outside the signature hash, and only `VERIFY` frames read them (`alt2-eip-8141.md:1211-1213`, `alt2-eip-8141.md:785-795`). The declaration is left to a "dependency scheme" (`alt2-eip-8141.md:1213`), no wrapper carries openings, and proof bytes are priced by length (`alt2-eip-8141.md:508-532`), not by `pcs_gas` (`leanpcs-draft.md:84`).
- **Alternative 3** sketches both uses with a `PCS` entry that holds the claim hashes, outside the signature hash with an empty `msg` and covered by it with an explicit one (`alt3-signature-list.md:14`, `alt3-signature-list.md:28-30`). EIP-8141 would have to open the `SIGPARAM` length and `SIGDATACOPY` beyond `ARBITRARY` (`eip-8141.md:895`, `eip-8141.md:917`), add the `VERIFY`-only rule and limit `ARBITRARY` to an empty `msg` (`alt3-signature-list.md:40-42`). The last two restrict behaviour that is valid at milestone 1 unless they ship with it.
- **Alternative 4** fits the second use with one explicit-`msg` claim per PCS claim under a new protocol verifier, checked with `HASCLAIM` (`alt4-eip-8141.md:1019-1034`). Three points would have to be decided: what `key` is (`alt4-eip-8141.md:111-114`), `MAX_CLAIMS = 64` (`alt4-eip-8141.md:43`) against the draft's 256 (`leanpcs-draft.md:42`), and one witness per claim (`alt4-eip-8141.md:1316`) against the draft's one STARK per transaction (`leanpcs-draft.md:119`). For the first use the text has no place for the transcript: `tx_body` is hashed without elision (`alt4-eip-8141.md:350`), raw witness bytes "are never readable by `tx.frames`" (`alt4-eip-8141.md:265`), and a verifier in the pure context cannot read the transaction's claims (`alt4-eip-8141.md:327`).

**Mempool aggregation.**

- **Alternative 1.** Witnesses are outside the transaction and its hash (`alt1-eip-8504.md:515`), so a node can aggregate without the sender and without changing hashes. The wrapper has EIP-8288's outer shape (`alt1-eip-8504.md:241`, `eip-8288.md:284`), but admission allows one transaction and mode 0 (`alt1-eip-8504.md:298-311`). Mode 1, wrappers of several transactions (`eip-8288.md:293`), the FOCIL structure (`eip-8288.md:358`) and the `eth` messages (`alt1-eip-8504.md:290`) would have to be added.
- **Alternative 2.** A node can drop, without the sender, a proof whose frame leaves the read flag clear (`alt2-eip-8141.md:1264`). Doing so changes the transaction's bytes between hops, and whether its hash changes is not determined (row 2 of section E). The text has no wrapper.
- **Alternative 3.** The note assumes it: "mempool nodes and builders fold it into the recursive STARK" (`alt3-signature-list.md:22`). Hashes and the sender are unaffected. EIP-8288's `dependencies(tx)` (`eip-8288.md:96-100`) and its limits per transaction (`eip-8288.md:342`) would have to be restated over entries.
- **Alternative 4.** Hashes and the sender are unaffected (`alt4-eip-8141.md:360`). The pooled form wraps one `tx_body` with one witness per claim (`alt4-eip-8141.md:1309-1316`), so one proof for many transactions needs a new `wrapper_version` or EIP-8288's wrapper, and step 5 of admission (`alt4-eip-8141.md:1267`) would have to accept an aggregate.

**EIP-8288.**

- **Alternative 1.** Its proof frame is EIP-8288's dependency verification frame restricted to leanSPHINCS, with the same mode, triple, constraints and `dependencies(tx)`, and the same values for the constants that the two share (`alt1-eip-8504.md:45-125`, `eip-8288.md:37-100`). At the block, the witness hash gives way to `dependency_proof_hash` and `block_deps_hash`, where Alternative 1 chose no dependency commitment (`alt1-eip-8504.md:356`); the body list gives way to a proof outside the body (`eip-8288.md:230`); and the witness gas gives way to `dependency_proof_gas`.
- **Alternative 2.** The text maps the triple to "a proof frame's `(verifier, msg, key)`" (`alt2-eip-8141.md:1266`), but the two texts do not combine as written: both modes are `4` (`alt2-eip-8141.md:115`, `eip-8288.md:37`), the scheme is an address, the charge stays based on length, and header and payload fields are not specified. Derived: at 13,300 gas per frame (`alt2-eip-8141.md:244`, `alt2-eip-8141.md:1248`), `MAX_VERIFY_GAS` (`alt2-eip-8141.md:906`) admits at most seven leanSPHINCS proof frames to the public mempool, against EIP-8288's `MAX_SIGS_PER_TX = 16`.
- **Alternative 3.** The note keeps the wrapper, the recursion and the block proof. It drops `DEP_VERIFY_FRAME_MODE` (`alt3-signature-list.md:42`) together with the frame-based definitions of dependencies, visibility, gas and limits (`eip-8288.md:84-134`, `eip-8288.md:419-436`), and gives no replacements.
- **Alternative 4.** The text maps claims to triples (`alt4-eip-8141.md:1385`). It replaces the frame mode by `tx.claims`, `FRAMEDATACOPY` visibility by `HASCLAIM`, the two header fields and the separate proof by one `claim_witnesses_hash` over a versioned byte string (`alt4-eip-8141.md:427-443`), and mode 0 by its pooled form. Without `block_deps_hash`, EIP-8288's check of header and proof without the transactions (`eip-8288.md:460`) is not available. Derived: `MAX_VERIFY_GAS` admits at most seven leanSPHINCS claims (`alt4-eip-8141.md:1139`).

## G. Findings and limitations

### Findings

Each finding is one sentence with its number and with how the number was obtained. A finding that goes against one alternative is stated in the same form as a finding that goes against another.

**Milestone 1**

1. Under each proposal's provisional values, a block of 200,000,000 gas holds 383 transfers in Alternative 1, 385 in Alternative 2, 383 in Alternative 3 and 270 in Alternative 4, against 7,677 on the baseline (measured, lifecycle harness).
2. In Alternative 4 the bound in bytes, `MAX_BLOCK_WITNESS_BYTES`, stops the block at 270 signatures with 9.0% of its gas used, so leanSPHINCS transactions alone cannot fill a block at milestone 1 and a higher gas limit does not raise that number (measured, lifecycle harness).
3. A transfer adds 521,805 gas to a block in Alternative 1, 519,009 in Alternative 2, 521,026 in Alternative 3 and 66,878 in Alternative 4, against 26,038 on the baseline (measured, lifecycle harness).
4. A node receives 7,893 to 8,073 bytes per transaction in the four, and the fullest block has 2.038 to 2.920 MiB, against 1.333 MiB on the baseline; Alternative 1 has the largest form between peers, 8,073 bytes, which is 108 bytes more than the form submitted, as in Alternative 3, against 3 bytes more in Alternatives 2 and 4 (measured, lifecycle harness).
5. In these implementations, Alternative 1's block import is slower than Alternative 2's at milestone 1, on many threads (46.23 ms against 9.51 ms for the fullest block) and on one thread (54.32 ms against 47.58 ms) (measured, lifecycle harness).
6. The same holds for Alternative 3 (45.97 ms and 53.28 ms) and, at 256 transactions, for Alternative 4 (32.31 ms against 6.69 ms on many threads, and 33.79 ms against 31.92 ms on one) (measured, lifecycle harness).
7. The many-thread part of findings 5 and 6 is a property of the implementations of Alternatives 1, 3 and 4, which verify a block's signatures on one thread: 256 signatures verify in about 26 ms on one thread and in about 1.3 ms on 32 (measured, micro-benchmark), which would bring their import of 256 transactions to 6.06 to 7.65 ms at best, the same order as the 6.69 ms measured for Alternative 2 (estimated, a lower bound).
8. The one-thread part of finding 5, which is 5.70 to 6.74 ms at the fullest block, is measured on the implementation that Alternatives 1 and 3 share; whether it comes from that implementation or from work that the two proposals add to every transaction was not investigated (measured, lifecycle harness).
9. Alternative 2's builder verifies every signature a second time, and it builds its fullest block in 48.53 ms, against 20.98 ms, 20.09 ms and 16.21 ms for Alternatives 1, 3 and 4 (measured, lifecycle harness).
10. Admitting a transaction by RPC takes 164.4 to 193.4 µs in the four, against 60.8 µs on the baseline, and one signature verification accounts for 94.6 to 98.1 µs of it; Alternative 1 is the slowest at both milestones (193.4 and 178.4 µs by RPC, 144.9 and 127.5 µs from a peer) and Alternative 4 the fastest (164.4 and 163.6 µs, 119.9 and 117.4 µs) (measured, lifecycle harness and micro-benchmark).
11. In Alternatives 1 and 3 at milestone 1, the sequential import path accepts a block whose header commits to another witness list, which the pipeline refuses; the sequential path of the baseline has the same gap, and Alternative 4 and milestone 2 do not (measured by test).
12. No fixture of a fork before Hegotá fails on any tree; of the 3,428 Hegotá fixture files, all fail on Alternatives 1, 3 and 4, which change the header, and 1,100 fail on Alternative 2, 1,060 of them on the transactions root because it changes the encoding of a frame transaction, 38 on the rejection reason that a fixture expects and 2 on gas used (measured by test).

**Milestone 2**

13. With aggregation by the builder, the fullest block holds 3,541 transfers in Alternative 1, 385 in Alternative 2, 3,591 in Alternative 3 and 2,989 in Alternative 4 (measured, lifecycle harness).
14. Alternative 1's gain rests on EIP-8288's charge of 30,000 gas per declaration taking the place of its witness charge of 495,360 gas, which Alternative 1's own text does not state (left open).
15. Alternative 3's gain rests on the same charge, and its text states no gas at all (left open).
16. Alternative 2's capacity does not grow, because a transaction still pays 495,360 gas for signature bytes that the block no longer carries (the capacity is measured, the charge is computed).
17. Alternative 4's gain comes from its bound in bytes, which stops binding, and a claim still pays 30,960 gas for witness bytes that the block no longer carries (the capacity is measured, the charge is computed).
18. Block construction takes the time of the proof: 8.9 s, 9.3 s and 7.6 s for the fullest blocks of Alternatives 1, 3 and 4, and 0.97 s for the 385 signatures of Alternative 2, at 386 to 398 signatures per second (measured, lifecycle harness; the rate is computed).
19. No implementation bounds the signatures of a block by proving time or gives the builder a deadline or a fallback, which is a liveness risk in the four (property of the implementations); under the provisional values the proof of the fullest block takes about 1 s in Alternative 2 and 7.6 to 9.3 s in the other three (measured, lifecycle harness).
20. A block with few signatures is larger at milestone 2: it has 202,167 to 204,062 bytes for one signature, against 8,579 to 8,651 bytes at milestone 1 (measured, lifecycle harness).
21. The aggregate proof is smaller than the signatures from 64 signatures up, and it verifies faster than the signatures on one thread from 128 signatures up (measured, standalone benchmark).
22. Per transaction, the fullest block imports in 17.9 to 18.2 µs in Alternatives 1, 3 and 4 and in 43.3 µs in Alternative 2, against 110.7 to 128.5 µs at milestone 1 (computed from the lifecycle harness); the difference between the four comes from the number of transactions over which one proof verification is spread, and at 256 transactions the four import in 14.23 to 14.57 ms (measured, lifecycle harness).
23. Alternative 2's block of 385 transactions imports more slowly on many threads at milestone 2 (15.41 ms) than at milestone 1 (9.51 ms), because one proof is verified on one thread where 385 signatures were verified on every thread (measured, lifecycle harness).
24. In Alternative 2 as implemented, a transaction has another hash in the block than in the pool, on a point that its text leaves open (measured by test; left open).
25. Aggregation by the builder does not reduce the volume of the mempool: in Alternative 1 the transactions of a block of 1.023 MiB are 27.262 MiB in the form that peers exchange, and the same relation holds in the other three (computed: the measured size of one transaction times the transactions included).
26. Proving does not scale with cores: 16 threads prove 3.8 times faster than one, and a second machine with the same processor and slower memory proves about 23% more slowly (measured, standalone benchmark); that the bound is memory bandwidth is inferred from those two numbers and was not measured.
27. The capacity of finding 13 is bounded by proving time before it is bounded by gas: at the measured rate a builder proves about 400 signatures in one second and about 800 in two, so a builder with such a budget fits about as many transfers in Alternatives 1, 3 and 4 as the 385 that gas admits in Alternative 2, or about twice that number (estimated from the standalone benchmark).
28. At milestone 2 the block of Alternative 1 has the most bytes per transaction of the three that grow: 303 bytes against 236 in Alternative 3 and 269 in Alternative 4, and its fullest block has 1.023 MiB with 3,541 transfers against 0.808 MiB with 3,591 and 0.768 MiB with 2,989 (measured, lifecycle harness).
29. The process that builds and imports the blocks has a peak resident memory of 0.55 to 0.62 GiB on the baseline and at milestone 1, and of 4.56 to 4.69 GiB in Alternatives 1, 3 and 4 and 3.29 GiB in Alternative 2 at milestone 2 (measured, lifecycle harness); the growth arrives with the prover, whose own peak in the standalone benchmark is 4.1 GiB.
30. The prover has a one-time setup of 0.72 to 0.77 s per process, which is outside every proving time of this report (measured, standalone benchmark).
31. In Alternative 2 as implemented, a transaction whose proof was stripped cannot return to the pool after a reorganization, because its signature is no longer in it (property of the implementation, on a point that the text leaves open).

**Complexity**

32. Over the two milestones Alternative 1 adds the most production lines, 3,702, against 3,658 for Alternative 3, 3,365 for Alternative 4 and 2,121 for Alternative 2 (computed from the line counts).
33. Alternative 4 deletes the most production lines, 797, and has the most lines added plus deleted, 4,162, against 3,910, 3,875 and 2,760 for Alternatives 1, 3 and 2 (computed from the line counts).
34. Alternative 2 changes no block, Engine API, peer-to-peer or consensus-layer code at milestone 1, and its milestone 2, where every block-side part is new, is the largest of the four at 1,130 added production lines (measured, line counter).
35. Alternatives 1 and 3 carry 832 added lines of peer-to-peer code for a provisional protocol version, because Alternative 1's text defines no messages for its wrappers (measured, line counter; left open).
36. Alternative 4's milestone 2 is the smallest of the four at 705 added production lines, and it changes no header field, Engine API field, peer-to-peer message or consensus-layer field (measured, line counter).
37. Alternatives 1 and 3 change the payload of the consensus layer at both milestones, Alternative 2 at milestone 2 alone and Alternative 4 at milestone 1 alone; in lines, the two changes of Alternatives 1 and 3 add 1,317 and 1,015 to the consensus client, and decoding by epoch 657 more, against one change of 1,279 lines for Alternative 2 and one of 1,285 for Alternative 4 (measured on one consensus client).

**Transition and specifications**

38. In the four alternatives one account authorizes transactions on both sides of the fork with unchanged code and storage, and a transaction that was signed and pooled before the fork is included after it (measured by test).
39. That transaction pays 465,360 gas less after the fork than its predecessor paid before it in Alternatives 1 and 3, and the same in Alternatives 2 and 4 (measured by test); the change of price also reaches transactions that are already signed, and one that declares the same dependency 17 times or more would pay more after the fork (computed from the two charges).
40. The leanPCS draft as written replaces the 96-byte triple, which is the layout that Alternative 1 would have deployed and that its accounts read (specification).
41. Alternative 1 does not say what becomes of its block fields, its consensus-layer list and its witness charge under aggregation, and milestone 2 is its second change of the Engine API and of the consensus layer (left open).
42. Alternative 2 defines neither a transaction hash nor the encoding of a stripped transaction, and it leaves the block, Engine API and consensus-layer fields of the aggregate proof to a later text (left open).
43. Alternative 3 defines no stage without aggregation, and it leaves its signer parameter, its wrapper and its gas to texts that do not define them (left open).
44. Alternative 4 gives version `0x01` of `claim_witnesses` no encoding, no discount rule and no rule for version `0x00`, and one header hash commits to the proof and to the raw witnesses together (left open).

### Results set against the authors' starting preference

The authors started this work with a preference for segregated witnesses, that is, for carrying the signature beside the transaction and outside what the transaction hash covers. Alternatives 1, 3 and 4 are designs of that kind, Alternative 4 is the one that uses the term, and Alternative 1 is the authors' own proposal. Alternative 2 carries the signature inside the transaction. The lists below place the findings against that preference, so that a reader can check that none was left out. A finding appears here with the number that it has above.

Findings that go against the preference, because the design with the signature inside the transaction does better or the segregated designs do no better:

- At milestone 1, carrying the signature beside the transaction saves nothing: a node receives 7,893 to 8,073 bytes per transaction in the four, and the fullest blocks are of the same order (finding 4).
- At milestone 1 Alternative 2 needs the least code (991 added production lines against 2,589 to 2,660), and it changes no block, Engine API, peer-to-peer or consensus-layer code (findings 32 and 34). The segregated designs change all of them at milestone 1 (finding 37), and Alternatives 1 and 3 carry 832 lines for a transport that Alternative 1's text does not define (finding 35).
- Over the two milestones Alternative 2 still adds the fewest production lines, 2,121 against 3,365 to 3,702 (finding 32).
- Alternative 2 fails 1,100 of the 3,428 Hegotá fixture files, and the segregated designs fail all of them, because they change the header (finding 12).
- In these implementations Alternative 2 imports a block faster at milestone 1 (findings 5 and 6). The part on many threads is a decision of the implementations (finding 7). The part on one thread, 5.70 to 6.74 ms against Alternatives 1 and 3, has no established cause and cannot be dismissed as implementation (finding 8).
- The larger capacity of the segregated designs at milestone 2 is a bound of gas. Under a proving budget of one or two seconds they fit about as many transfers as Alternative 2, or about twice as many (finding 27), and the missing deadline exposes them to 7.6 to 9.3 s of proving where Alternative 2 is exposed to about 1 s (finding 19).

Findings that go against Alternative 1, the authors' proposal, in particular:

- It has the slowest admission of the four at both milestones (finding 10) and the largest form between peers (finding 4).
- At milestone 2 its block has the most bytes per transaction of the three whose capacity grows (finding 28).
- It adds the most production lines over the two milestones, 3,702 (finding 32).
- Milestone 2 is its second change of the Engine API and of the consensus layer, and its text does not say what becomes of the fields and of the charge of milestone 1 (findings 14 and 41). In the consensus client that was used, its change at milestone 2 is the only one that required decoding by epoch (section D).
- The change of price at the fork reaches its transactions that are already signed, as it does in Alternative 3 (finding 39).
- The leanPCS draft as written replaces the layout that it would have deployed (finding 40).

Findings that go against Alternative 4 in particular:

- Under its provisional bound in bytes, leanSPHINCS transactions alone cannot fill a block at milestone 1: 270 signatures, 9.0% of the gas (finding 2).
- It has the largest change of the four by lines added plus deleted, 4,162, and the most deleted lines, 797 (finding 33).
- At milestone 2 a claim still pays for witness bytes that the block no longer carries, and the text defines neither the encoding nor the rules of the version that carries the proof (findings 17 and 44).

Findings that go for the preference:

- At milestone 2 the segregated designs change less: Alternative 4's change is the smallest (705 added production lines, no header, Engine API, peer-to-peer or consensus-layer field), and Alternative 2's is the largest (1,130), because every block-side part is new for it (findings 34 and 36).
- In Alternative 2 as implemented, aggregation changes the transaction's hash between the pool and the block, and a transaction whose proof was stripped cannot return to the pool after a reorganization; in the segregated designs the transaction is the same bytes before and after (findings 24 and 31).
- Where gas is the bound, the capacity of Alternatives 1, 3 and 4 grows at milestone 2 to 2,989 to 3,591 transfers and that of Alternative 2 stays at 385 (findings 13 and 16). This follows from the gas rule that each text states or implies, not from where the signature is carried: a text for Alternative 2 could lower the charge too.
- Alternative 4 has the lowest gas per transfer and the fastest admission of the four (findings 3 and 10).

What the evidence supports, taken together: at milestone 1 alone, the measurements give no reason to prefer segregated witnesses, and the code counts favour the signature inside the transaction. The case for segregated witnesses rests on milestone 2 and on the roadmap after it (section F), where the differences measured here are smaller changes and an unchanged transaction, and where the capacity difference depends on gas rules that are provisional or not written and on a proving time that the experiment did not bound. The experiment does not decide between the two. It measures what each costs at each milestone.

### Implementation asymmetries and their effect on comparability

The four branches were written at different times and do not make the same engineering choices. The rows below are the differences between the implementations that move a reported number. Each says which numbers it affects and by how much, so a reader can discount it. None of them was removed before measuring: the branches were measured as they are.

| Asymmetry | Where | Numbers it affects | Size of the effect (measured unless noted) |
|---|---|---|---|
| Signatures of a block are verified inside transaction execution, which the pipeline runs on every thread, or in one loop on one thread before execution | Inside execution: Alternative 2. One loop: Alternatives 1, 3 and 4 | Import on the pipeline path at milestone 1 | 9.51 ms against 46.23 ms, 45.97 ms and 34.28 ms at the fullest block (385, 383, 383 and 270 transactions). On one thread: 47.58 ms against 54.32 ms, 53.28 ms and 35.23 ms |
| The builder verifies every signature again while it executes, or reuses what the pool verified | Again: Alternative 2. Reuse: Alternatives 1, 3 and 4 | Block construction at milestone 1 | 48.53 ms against 20.98 ms, 20.09 ms and 16.21 ms at the fullest block |
| A difference at import that remains on one thread | Alternatives 1 and 3 against Alternative 2 | Import, both paths, milestone 1 | 5.70 to 6.74 ms at the fullest block, about 15 to 18 µs per transaction (computed). Cause not determined |
| Peer-to-peer transport of the signature: a provisional protocol version of its own, or the existing messages | Own version: Alternatives 1 and 3. Existing messages: Alternative 4. None needed: Alternative 2 | Lines of code, component "P2P networking" | 832 added lines against 112 and 0 at milestone 1 |
| Metrics added for the feature | Alternatives 1, 3 and 4 have them, Alternative 2 does not | Lines of code | 147, 147 and 126 added lines |
| The sequential import path does not compare a block's body with its header | A property of the client; visible on Alternatives 1 and 3 at milestone 1 | One negative test | A block whose header commits to another witness list is refused by the pipeline path only |
| Alternative 3 is one commit on top of Alternative 1 | Alternatives 1 and 3 | Every number of the two | Their results are two measurements of one implementation with the declaration moved, not two independent implementations: where they agree, the agreement confirms nothing about the proposals |
| Alternatives 3 and 4 were written starting from the tree of Alternative 1, and Alternative 2 from the baseline | Alternatives 3 and 4 | Lines of code | A count is the net difference from the common base, so what a branch inherited and kept is counted for it and what it removed is not. An implementation of Alternative 4 written from the baseline would give other counts; how different was not measured |
| The baseline tree is built with another compiler version (Rust 1.93.0 against 1.97.1) | Baseline against the eight trees | Every time compared with the baseline | Not measured. It does not affect a comparison between alternatives |
| Handling of a chain that schedules LStar without IStar, order of trailing header fields at LStar, reading of an absent proof field in the Engine API | Differs between branches (limitations below) | None that was measured | None |

How to read the import numbers given the first and third rows: the comparison on many threads at milestone 1 compares a parallel verification with a sequential one, not two proposals. The comparison on one thread removes that difference and leaves the third row. The micro-benchmark bounds what a parallel loop would give Alternatives 1, 3 and 4: 256 verifications take 25.5 to 26.7 ms on one thread and 1.26 to 1.27 ms on 32 across the eight trees (measured), so their import of a full block on many threads would be near Alternative 2's (estimated, not measured). At milestone 2 the difference disappears: every branch verifies one proof on one thread.

### Architectural properties and implementation decisions

The same results, sorted by where they come from. A property in the first table follows from a proposal's text and its provisional values, so another client would meet it too. A row in the second table is a decision of these implementations or of this client, and another implementation could decide otherwise without leaving the proposal.

| Follows from the proposal | Alternatives | Result it produces |
|---|---|---|
| The 7,740 signature bytes are inside the transaction, or beside it | Inside: 2. Beside: 1, 3, 4 | Transaction of 7,947 bytes against 144 to 216 plus 7,740 beside; what the transaction hash covers; whether the block, the Engine API, the peer-to-peer form and the consensus layer change at milestone 1 (they do not for Alternative 2) |
| Verification is a call that a frame makes during execution, or a check of the block before execution | During execution: 2. Before: 1, 3, 4 | In Alternative 2 verification is ordered with execution and takes whatever parallelism execution has. In the others it is independent of execution and may run on any number of threads before it; Alternative 4's text says so, the others allow it |
| The price of a signature byte | 64 gas through the calldata floor or an equal witness charge: 1, 2, 3. 4 gas: 4 | About 520,000 gas per transfer against about 67,000; a block of 200,000,000 gas is full of gas at 383 to 385 transfers in Alternatives 1 to 3 |
| A bound in bytes on the signatures of a block | 4 (`MAX_BLOCK_WITNESS_BYTES`, 2 MiB, provisional) | 270 signatures per block at milestone 1 whatever the gas limit; 9.0% of the block's gas used |
| What the text says a transaction pays once its signature is aggregated | EIP-8288's 30,000 per declaration: 1 and 3 (by reference to EIP-8288; Alternative 1's own text does not state it). Unchanged: 2 (stated). Not defined: 4 | Transfers per block at milestone 2: 3,541 and 3,591; 385; 2,989. These are bounds of gas; with a proving budget of one or two seconds the bound is about 400 or 800 signatures in the four (finding 27) |
| Whether aggregation changes the transaction as the block carries it | Changes: 2 (the proof leaves the transaction). Does not: 1, 3, 4 | Transaction hash differs between pool and block in Alternative 2, on a point its text leaves open |
| Where the aggregate proof goes | New block, header, Engine API and consensus fields: 1, 3 (replacing those of milestone 1) and 2 (first ones). The existing opaque field under a new version byte: 4 | Milestone 2 changes no header, Engine API, peer-to-peer or consensus-layer field in Alternative 4 |
| Properties of the aggregation backend, common to the four | all | A proof of about 200,000 to 325,000 bytes whatever it covers; about 10 ms to verify on one thread; about 385 to 420 signatures proven per second on the measurement host; one proof at a time |

| Decision of the implementation or of the client | Alternatives | What another implementation could do |
|---|---|---|
| Verify a block's signatures in one loop on one thread | 1, 3, 4 | Verify them in parallel before execution |
| Verify every signature again in the builder | 2 | Reuse the result of pool admission |
| Carry the wrapper on a provisional peer-to-peer protocol version | 1, 3 | Any transport: Alternative 1's text defines no messages |
| Make the proof at the end of the build, with no bound on the signatures, no deadline and no fallback | 1, 2, 3, 4 | Bound the signatures by proving time, prove leaves while the block is assembled, fall back to a block without them. That a builder must prove is architectural; how it schedules the work is not |
| The sequential import path trusts its caller to have compared body and header | client | Compare them in that path |
| The gas cap of EIP-7825 is checked at execution and not at pool admission | client, visible on 1, 2, 3 | Check it at admission |
| The consensus client tells payload containers apart by their bytes | consensus client | Decode by fork; the 657 lines that add this are charged to no alternative |
| The accounts of the harness read their declaration at a fixed position | harness, all four | Pass the position in the frame's data, as the branches' own example accounts do (64 and 32 bytes of data for Alternatives 1 and 3, which gave transactions of 281 and 175 bytes in an earlier comparison, against 216 and 144 here) |

One result is in neither table because its origin is not known: the import difference that remains on one thread between Alternatives 1 and 3 and Alternative 2.

### Limitations

- **One execution client.** Every time and every line count is that of one client. Another client's architecture would give other numbers, and some of the differences above are properties of this client's code (findings 7, 8 and 11).
- **One machine.** Every time was measured on one machine. The proving times hold for that machine: a second machine with the same processor and slower memory proves about 23% more slowly.
- **Provisional values.** Every result on gas and capacity, and every result that follows from the number of signatures in a block (its size, its construction time and its import time at the fullest block), holds for each proposal's provisional constants. Nothing was normalized.
- **The harness runs in one process.** A peer's transaction is decoded and admitted without the round trip of announcement and request. The builder and the importing nodes share a process, so an importing node never pays the one-time setup of proof verification.
- **No build deadline.** The harness lets the builder run until nothing more fits. Construction time is the time to drain the pool, not a time within a slot.
- **Accounts and senders.** Every account reads its declaration at a fixed position, so the transactions are smaller than those of the implementations' own example accounts (216 and 144 bytes here against 281 and 175 for Alternatives 1 and 3). Every sender is its own payer and sends one transaction per block.
- **Baseline compiler.** The baseline tree is built with Rust 1.93.0 and the other trees with Rust 1.97.1.
- **Alternative 3.** Alternative 3 is a design note. Its milestone 1 borrows the witness machinery and the witness charge of EIP-8504, so its milestone-1 numbers are those of Alternative 1 with the declaration moved.
- **Assumptions of milestone 2.** No text specifies milestone 2 normatively. The encodings (the stripped frame, version `0x01` of `claim_witnesses`, `DEPS_HASH`), the hash of a stripped transaction, the treatment of version `0x00`, where the proof is stored and how it travels, and the fork itself (IStar) are choices of the experiment, listed in sections C and E.
- **Cases that the branches treat differently and that no measurement exercises.** On a chain that schedules LStar without IStar, Alternatives 1, 3 and 4 apply the rules of IStar from LStar, and Alternative 2 has no aggregate proof. The header of an LStar block has `burned_fees` before the two proof commitments in Alternatives 1 and 3, and after the commitment in Alternatives 2 and 4. An Engine API payload without the proof field is read as an empty proof in Alternative 1 and answered `INVALID` in Alternative 2.
- **Consensus client.** The consensus-layer changes were implemented and unit-tested on one client and were not run on a network with their execution-client branches.
- **Fixtures.** The Hegotá fixtures cannot run on the branches that change the header, so for Alternatives 1, 3 and 4 the evidence at Hegotá is their own suites and the common checks.
- **Stateless execution.** The stateless guest rejects these blocks, so nothing here says what the proposals cost a stateless node.
- **Not implemented.** There is no mempool aggregation and no leanPCS in the experiment. Section F is at the level of the specifications, and the effect of mempool aggregation on a builder's proving time was not measured.
- **Values that milestone 2 does not update everywhere.** In Alternatives 1 and 3 at milestone 2, the gas that RPC shows for a pending frame transaction, the rewards of `eth_feeHistory`, the tip estimator, the order of prewarming and the gas pre-check of the L2 sequencer keep the values of Hegotá. They are displays or heuristics and do not decide validity.
- **Limits that the implementations do not enforce everywhere.** The gas cap of EIP-7825 on a frame transaction is enforced at execution and not at pool admission in every tree, the baseline included. Alternatives 1, 3 and 4 do not bound the signature bytes that the pool holds in total; for Alternative 2 this was not examined.
- **Differences that were not investigated.** They are listed with the other open points in the next subsection.

### Uncertainties and assumptions that were not verified

- **Suite results of the branches.** The pass counts of each branch's own test suite and its lint results are the implementers' reports of their runs. They were not run again for this report. The twelve common checks were run again on the measurement host before every measurement, and the regression runs were made for this report.
- **Trees.** The milestone-2 measurements of Alternative 4 ran on a tree copied from a helper branch. Its git tree hash equals that of the branch tip cited in section H, and that equality is the only link between the two.
- **The one-thread import difference of Alternatives 1 and 3** has no established cause (implementation or proposal).
- **Admission at milestone 2** is about 14 to 15 µs faster per transaction on Alternatives 1 and 3 than at milestone 1, with the same transactions. Not explained.
- **The gas differences of Alternative 2 on existing fixtures** (34 cases in 6 files, section B) were not traced case by case. Every case that names an address names one of the three addresses of its verifier precompiles, and the code explains both directions of the difference (a warm address, and a failed call that consumes the gas forwarded to it: 18 cases use about 2 million gas more). No run confirms that explanation for each case.
- **The construction time of Alternative 4's fullest block at milestone 1** (16.21 ms for 270 transactions, against 7.65 ms for 256) is not explained.
- **What bounds the prover.** That proving is bound by memory bandwidth is inferred from two measurements (the scaling with threads, and a second machine with slower memory). The cause was not measured, and the two machines differ in other respects too. The memory modules and the frequency settings of the two machines come from a hand-written note, not from a recorded output.
- **Estimates.** The import times that Alternatives 1, 3 and 4 would have with parallel verification, the number of signatures at which a proof verifies faster than parallel native verification, and the number of signatures that fit a proving budget of one or two seconds are extrapolations. No run measured them.
- **Milestone 2 follows choices of the experiment**, not normative text: the fork (IStar, added to the client), the encoding of a stripped frame and the hash of a stripped transaction (Alternative 2), the encoding under version `0x01` and the fate of version `0x00` (Alternative 4), `DEPS_HASH`, how a syncing node obtains the proof, and, for Alternative 1, that EIP-8288's charge replaces its witness charge. Other choices would give other numbers: in particular the transfers per block of Alternatives 1 and 3 at milestone 2 depend on the last one.
- **Alternative 3 at milestone 1** is an adaptation: the note defines no stage without aggregation, and the witness list, its commitment, its transport and its charge are borrowed from EIP-8504.
- **Consensus client.** No variant was run against its execution-client branch. That the two sides agree on the payload is shown by unit tests of each side, not by a network.
- **Hegotá behaviour of Alternatives 1, 3 and 4** outside their own tests cannot be checked with existing fixtures, which fail at the header.
- **Security of the implementations** was not audited. An automated review of the commits raised the unbounded proving work of the builder and, on Alternative 4, a missing size bound on the pooled form, which was then added; nothing else was examined.
- **One machine, one run.** Each configuration was measured in one campaign of 30 iterations. Run-to-run variation across campaigns, machines of another architecture and builds without the host's instruction set were not measured. The prover's sensitivity to memory was seen on one second machine.
- **Reach of the independent check.** The check of the report against the raw records (section H) covered sections B, C, D, G and H and the transition tests of section E. It did not cover sections A and F and the rest of E, which read the specifications, and it compared the totals of the line counts with git but did not recompute the attribution of lines to components.
- **Specification revisions.** The four texts and EIP-8288 are drafts that changed during the work; the report holds for the revisions listed in section A.

## H. Reproducibility

Paths in this section are relative to the root of the experiment's repository. The branches of the execution client are published in `lambdaclass/ethrex` and those of the consensus client in `lambdaclass/ethlambda`; `COMMITS.md` has a permanent link for every published commit of this section, and says which commits belong to local working branches that are not published.

### Machine and build

| | |
|---|---|
| Host | `measurement-host` |
| Processor | AMD Ryzen 9 9950X3D, 16 cores, 32 threads |
| Memory | 2 × 32 GB DDR5, running at 4800 MT/s (the harness reports 64,967,741,440 bytes) |
| Operating system | Debian 13, Linux 6.12.113+deb13-amd64, x86_64 |
| Frequency scaling | amd-pstate active, governor powersave, EPP performance |
| Compiler | rustc 1.97.1 (8bab26f4f 2026-07-14), LLVM 22.1.6; rustc 1.93.0 for the baseline tree |
| Client build | release profile: `opt-level = 3`, `lto = "thin"`, `codegen-units = 1`; `RUSTFLAGS="-C target-cpu=native"`; no debug assertions |
| Benchmark build | release profile: `lto = "thin"`, `codegen-units = 1`; `-C target-cpu=native` |
| leanVM | revision `92a97c919b2f2d6fe09853090b6b23f781ecec07`, for native verification and for aggregation |

### Parameters

- **Lifecycle.** The block gas limit is 200,000,000. The block sizes are 1, 16, 64, 128, 256 and the fullest block, and 256 and the fullest block in the one-thread run. Every configuration has 3 warm-up iterations and 30 timed iterations. The fullest block is offered the number of transactions that gas admits plus 8. The `VERIFY` frame and the call each have a gas limit of 50,000. The maximum fee is 10 gwei and the priority fee is 1 gwei.
- **Threads.** Pool admission, the builder's execution and the sequential import path use one thread. The pipeline executes on 32 threads, or on one when `RAYON_NUM_THREADS=1`, and computes the state root on a pool of 17 threads. The prover uses its own pool, sized from the machine's cores, in every run: `RAYON_NUM_THREADS` does not size it, so the one-thread run does not make proving single-threaded.
- **Micro-benchmark.** It takes 1,000 single verifications, and 30 timed batches of 256 verifications over 16 distinct signatures, on 1 thread and on 32 threads.
- **Standalone benchmark.** It has 26 configurations, one process each: 13 batch sizes from 1 to 4,096 signatures with 30 iterations and 2 warm-up iterations; four leaf sizes and three code rates with 30 iterations and 1 warm-up iteration; five thread counts with 10 iterations; and one configuration with two rates.
- **Statistics.** The median, the 95th percentile (nearest rank) and the sample standard deviation are computed over the timed iterations, and for admission over every transaction offered in them (30 times the transactions offered). Every raw sample is kept.

### Commits and trees

| Tree | Branch | Commit | Git tree that was measured |
|---|---|---|---|
| Baseline | `bogota-devnet-2` | `c9d292a4997faec4578598805f13ad04c1566c5d` | |
| Baseline with the harness | `pqx-base` | `6cf389db73a59770978188ebc9cd37ad31d01953` | `b587397f57d7964202b3959737338dc5e9f9dbc5` |
| Alternative 1, milestone 1 | `eip-8504-proof-frames` | `1b8a96a44bf849b7e5a445e3924724ec527fe465` | `6b0f4b3e87d92936746b420d31e2c25bebca4077` |
| Alternative 1, milestone 2 | `eip-8504-proof-frames` | `4bf8a36b8d0312aefe4771a943c8817a94067f64` | `48505021d477a623f6c8a5a3ae3390ecd4bf4b5e` |
| Alternative 2, milestone 1 | `eip-8141-proof-frames` | `af1dc758683ff2adab621dc75077361ef2978db7` | `d4f4ef78b0af831716176769f807434294cc4e94` |
| Alternative 2, milestone 2 | `eip-8141-proof-frames` | `a696cc0dca8c5d0378ccb1ef85ff4c62005f7ef5` | `bba3fd299182e53d9e122e5272f417a301182a64` |
| Alternative 3, milestone 1 | `eip-8141-leansphincs-signature-list` | `ba032e3075b62201fe45e9c47b0fa8020ad333a0` | `a68e58fdb1c80ca795796ac3d25dda6a66d4fbfd` |
| Alternative 3, milestone 2 | `eip-8141-leansphincs-signature-list` | `34401096753994ab35360f34addf6686a38d8c7a` | `4634c666ec8843b4ff7415bd4bc904012df61a8a` |
| Alternative 4, milestone 1 | `eip-8141-segregated-claims` | `4e36b45f5a32cfddeec9a4251365df57f447c972` | `06079b5212213012e1d5ed128b0abdf140ffc414` |
| Alternative 4, milestone 2 | `eip-8141-segregated-claims` | `95da93b97c8bf41946aaee11a6bc7ef688490568` | `b556ca11e3d3817839e490da34dadc78d68a2bb8` |

The table gives, for each measured tree, the commit to cite and the git tree hash that was recorded when the tree was copied to the measurement host.

- Each branch holds both milestones: milestone 1 is measured at the commit that holds the tree of milestone 1 together with the harness, and milestone 2 at the tip.
- The tree of Alternative 4 at milestone 2 was copied from another branch whose tree is identical to the tip's.
- The line counts of milestone 1 run from the toolchain commit (`f3aac51f9252ddab98264507daccd2176d354296`, and `9cfa8b9976deaf0735be43fe417fed95ae0804a9` with the same tree on the branch of Alternative 2) to the trees of milestone 1 without the harness: `897a4fc9ecd869a8b86e99167fef46404ab1c50b`, `f9256461acad49df759b354edb2a167585522667`, `24d7d20cf958517d8dcf3e59a9f03d3fd05dd3d0` and `cec6323192984e0d2058ca7c54b52433054f6468` for Alternatives 1 to 4. The commits that add the IStar fork are `eb4b67bad43d6466fe591e68c69e2ffbbfa9e080`, `cb9d8f67614a3eae1b8d9df61e575b83b62c08cf`, `d287a35e2b3500748bb11d5d63063b3350ab13c4` and `d571e66d71c992ea939987088483a8a7d875a418` on the four branches; the counts were taken on the commits of the same patch on the working branches (`d55b5494761f0aacab331aa3760cd2c6be0fb1e7`, `57c26b17f69d8ea62d0e5d2659f429e1a90cf2bd`, `ee703f6f1dd0bf89c6732da9412ff81c313b0136` and `0de02f663803cd4b9e318841c8a3a35cac3cc8dc`).
- The regression runs used the baseline at `c9d292a4997faec4578598805f13ad04c1566c5d`, those trees of milestone 1, and trees identical to the tips.
- The consensus client's branches have the same names: `eip-8504-proof-frames` and `eip-8141-leansphincs-signature-list` at `943112440ff0f342e8ebebb46187c90e85263140`, `eip-8141-proof-frames` at `9d66ae104cc118cb98ba638c38c536b63ec4472f`, and `eip-8141-segregated-claims` at `44ecfb324c198aac845a92131ab519d84358e2a1`.
- The consensus client's counts of section D are taken against its commit `30ad953c2035d2651d3bccbcb26b313ade010970`, without two commits of the branch that are not the feature (`65e3716754d85e350a4229adee53a5c118711fac` and `2debc1bfb7392ea4548034c36008a8815e5c659f`, 2 files, +80 -7). The rows are: the witness list at `7aef8bd75316078010193684715359b26b5c2be6`; the opaque byte list at `44ecfb324c198aac845a92131ab519d84358e2a1`; decoding by epoch, the commit `a09a4b6f27cfd4f783acfc2c3a7e9172754432ad`; the proof field that replaces the list, the commit `ff97b3fc4762b5ebdde0fc3347f3dbbce77c050b`; and the proof field of Alternative 2 at `be5ff38773306f250d88899f0430ab9bddf8bebf`. The branch tips add one commit that names the epoch after IStar. The variant built for comparison, which appends the proof field and keeps the list, is the branch `pqx-cl-a1-m2-append` at `70d6159cfd30bde9d3eea48c5c1fbb6b413a75e0`.
- The three files of the harness that are the same on every branch have the SHA-256 hashes `6c0b7a463ee1220247a30ecb1f1c0e4001cfbf13c560a90327281af528cac025` (`lifecycle.rs`), `48d4e610594f7cbe34a904035a38f0bef6c52811b2a1803fa594372692964d5f` (`checks.rs`) and `91384933af5eb638a47a5ff29c81f33dbe903129b379059952d3ab3a7fc48b28` (`mod.rs`). Each run records the hashes of `lifecycle.rs`, of `checks.rs` and of its adapter.

### Commands, in order

```sh
# 1. Copy a working tree to the measurement host and record the git tree that is copied.
scripts/push-source.sh <host> <label> <ethrex checkout>

# 2. On the host: for each label, build, run the twelve checks, then the three measured steps.
#    The fork argument is hegota for every label: the adapters of milestone 2 activate IStar
#    at the genesis block themselves.
scripts/life-campaign.sh base:hegota a1-m1:hegota a2-m1:hegota a3-m1:hegota a4-m1:hegota \
                         a1-m2:hegota a2-m2:hegota a3-m2:hegota a4-m2:hegota

# 3. Summarize the campaign and build the tables of the report.
scripts/life-analyze.py data/life-office-4
scripts/report-tables.py data/life-office-4 data/complexity report/generated

# 4. The standalone benchmark of the prover.
(cd aggbench && cargo build --release)
scripts/agg-campaign.sh
scripts/agg-analyze.py data/agg-office-4

# 5. The regression runs, one per tree, and their comparison with the baseline.
scripts/ef-regression.sh <ethrex checkout> <label>
scripts/ef-regression-compare.py data/ef base a1-m1 a2-m1 a3-m1 a4-m1 a1-m2 a2-m2 a3-m2 a4-m2

# 6. The line counts.
scripts/complexity.py <ethrex checkout> <base> <head> --label <name> --json <output file>
```

The campaign of step 2 runs these commands in each tree, with `RUSTFLAGS="-C target-cpu=native"`, `PQX_GAS_LIMIT=200000000`, `PQX_ITERATIONS=30`, `PQX_ITERATIONS_LARGE=30` and `PQX_WARMUP=3`:

```sh
cargo test --release -p ethrex-test --test ethrex_tests --no-run
cargo test --release -p ethrex-test --test ethrex_tests -- --nocapture pqx::checks
cargo test --release -p ethrex-test --test ethrex_tests -- \
  --ignored --nocapture --test-threads=1 pqx::lifecycle::measure
RAYON_NUM_THREADS=1 PQX_N=256,max cargo test --release -p ethrex-test --test ethrex_tests -- \
  --ignored --nocapture --test-threads=1 pqx::lifecycle::measure
cargo test --release -p ethrex-test --test ethrex_tests -- \
  --ignored --nocapture --test-threads=1 pqx::lifecycle::verification_microbenchmark
```

The regression runs execute `cargo test --profile release-fast --no-fail-fast` in the client's runner of blockchain fixtures. The line counts of milestone 2 pass `--exclude test/tests/pqx`, which leaves the harness out.

### Raw data

The campaigns write to `data/life` and `data/agg` on the measurement host. The copies listed here carry the name of the host.

| Data | Where |
|---|---|
| Lifecycle campaign: one record per tree, workload and block size, with every raw sample | `data/life-office-4/*.results.jsonl` |
| Micro-benchmark | `data/life-office-4/*.microbench.jsonl` |
| Machine, build, thread settings and where signatures are verified, per run | `data/life-office-4/*.meta.*.json` |
| Logs of the twelve checks on the measurement host | `data/life-office-4/logs/*.checks.log` |
| Summaries of the lifecycle campaign | `data/life-office-4/summary.{md,csv,json}` |
| Tables and data of this report | `report/generated/` (`tables-*.md`, `lifecycle-m1.csv`, `lifecycle-m2.csv`, `lifecycle.json`) |
| Standalone benchmark, raw lines and summaries, for the two hosts | `data/agg-office-4/`, `data/agg-office-2/`, `data/agg-hosts.md` |
| Regression runs: logs, verdict per fixture file, comparison | `data/ef/` |
| Line counts per tree, with the count of every file | `data/complexity/` |
| Git tree of every measured tree | `data/runs/*.source.txt` |
| The independent check of this report against the raw records | `report/VERIFICATION.md` |
| The harness and its adapters | `harness/` |
| The benchmark of the prover | `aggbench/` |
| The specifications at the revisions of section A | `specs/` |

### The quiet-machine gate

Other jobs may start on the measurement host, so every measured step runs behind a gate.

- Before a step, the script waits until no process that is not the experiment's has used more than half a core in three checks in a row, ten seconds apart.
- During the step, it samples the processes every five seconds.
- A step in which a sample saw such a process is discarded and repeated. Only a clean step reaches the result files, and a log keeps one line per attempt, with the load of the machine.
- In the lifecycle campaign the 27 steps, three for each of the nine trees, ran clean at the first attempt, and no step was discarded.
- In the standalone benchmark on the host of the timing tables, eight attempts were discarded and repeated, three at 256 signatures and five at 512, and the result files hold the 26 clean configurations.

### Verification of the numbers

After the report was written, a second reader that had not taken part in the measurements checked it against the raw records, without building or running anything.

- **What it did.** It regenerated the tables of `report/generated/` from the summaries and compared them byte for byte; compared the 342 rows of the lifecycle summary with the raw records; recomputed the median, the 95th percentile and the standard deviation of all 1,710 timing series from the raw samples, and the 26 rows of each summary of the standalone benchmark from its raw lines; compared 42 tables cell by cell and about 830 numbers in the prose of sections B, C, D, G and H and of the transition tests of section E; resolved every commit and tree of this section; and compared the line totals with git.
- **What it found.** Two statements were wrong (which fixture files of Alternative 2 differ in gas used, and that the stateless guest does not change at milestone 2), two had no support in the data (the cause of the prover's scaling was stated as measured, and a limitation named three alternatives where the data say the same of every tree), and seventeen were imprecise, most of them a label of measured on a computed value. It also listed ten results that were in the data and not in the findings, several of them against Alternative 1. This revision corrects all of them and adds those results to section G. Apart from them, every cell and number matched or recomputed.
- **Where it is.** `report/VERIFICATION.md` has each item with the line it refers to in the revision that was checked, the source that contradicts or supports it, and the correction.
- **What it did not cover.** It ran no test, so test counts and lint results remain the implementers' reports; it did not recompute the attribution of lines to components; and it did not check sections A and F and the rest of E, which read the specifications.

