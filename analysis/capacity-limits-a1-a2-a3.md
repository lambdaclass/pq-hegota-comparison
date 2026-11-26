## Limits on leanSPHINCS frame transactions per block, per alternative

Read-only: nothing was built or run. Every number comes from reading code and spec text. The execution gas of the VERIFY and SENDER frames is estimated, not measured.

**Roots**
- W1 (Alternative 1) = `<checkouts>/ethrex-wt/pqx-a1`
- W2 (Alternative 2) = `<checkouts>/ethrex-wt/eip-8141-proof-frames`
- W3 (Alternative 3) = `<checkouts>/ethrex-wt/eip-8141-leansphincs-signature-list`
- Specs = `<experiment>/specs/`

W3 is W1 plus one commit. Every file except `crates/common/types/transaction.rs` and `crates/vm/levm/src/vm.rs` has the same line numbers in W1 and W3. Paths below are relative to the root: `payload.rs`, `blockchain.rs`, `mempool.rs` and `dependency_witnesses.rs` are in `crates/blockchain/`; `transaction.rs` is `crates/common/types/transaction.rs`; `vm.rs` is `crates/vm/levm/src/vm.rs`; `levm/mod.rs` is `crates/vm/backends/levm/mod.rs`; `validation.rs` and `constants.rs` are in `crates/common/`.

Kinds: C = consensus/block validity, B = block builder, M = mempool admission policy, P = p2p/transport, E = Engine API.

## Answers to the critical questions

- **Gas binds first in all three, by a wide margin.** Expected counts at 200M: A1 about 385, A2 about 389, A3 about 387 transactions. Those blocks are about 3.1 MB, 37% of the 8,388,608-byte size cap.
- **The size check includes the witness list (A1, A3).** Import uses `block.length()` (`validation.rs:38-39`), and `RLPEncode for Block` encodes `body.dependency_witnesses` (`crates/common/types/block.rs:56-66`). The builder adds `witness.length()` (7,743 bytes each) for every new witness (`payload.rs:1027-1040`).
- **Builder and import use the same constant but not the same byte count.** Both compare against `MAX_RLP_BLOCK_SIZE` = 10,485,760 − 2,097,152 = 8,388,608. The builder's running sum differs from `Block::length()` in three ways (already so at baseline `c9d292a49`):
  - It adds `encode_canonical_len()`, which omits the 2–3 byte RLP string header each typed transaction gets inside a block.
  - It ignores growth of the list headers and of header fields set at finalize.
  - It adds a transaction's size before applying it and never subtracts it if the apply fails.
  
  Net effect: a block built exactly at the cap can exceed it by about 3 bytes per transaction. This cannot happen at 200M gas.
- **Signature bytes cost 64 gas each in all three.** That caps them at 200M / 64 = 3,125,000 bytes per block, so EIP-7934 cannot bind before gas until the gas limit passes roughly 537M.
- **One pending frame transaction per sender is true.** The rule is `check_frame_tx_sender_pending`, error `MempoolError::FrameTxSenderAlreadyPending` (W1/W3 `mempool.rs:751-776`, W2 `mempool.rs:681-706`), run under the pool write lock in `add_transaction_inner`. Only a same-identity replacement with a 10% bump is allowed.
- **There is also one pending frame transaction per payer, stricter than the spec.** Every payer, including a self-paying sender, is treated as a non-canonical paymaster (`levm/mod.rs:3717` in all three; the canonical code hash is a zero sentinel). So `FRAME_TX_MAX_PENDING_NONCANONICAL_PAYMASTER = 1` applies to all payers. A shared sponsor gives one transaction per block; the measurement needs N distinct self-paying senders.
- **The EIP-7825 cap (16,777,216) on a frame transaction is enforced only in the VM**, in `execute_frame_tx` (builder and import). Mempool admission compares `Transaction::gas_limit()` (= `max_gas()`) against `TX_MAX_TOTAL_GAS_LIMIT_AMSTERDAM` = 4,294,967,295 and against the head block gas limit. `validate_static_constraints` does not contain the cap, although `alt2-eip-8141.md` lists it under static Constraints.
- **Builder accounting for a frame transaction** (same code in all three):
  - Skip the sender if `remaining_gas < min(max_gas, 2^24)`.
  - Then `check_2d_gas_allowance`: regular = `max(mandatory + data_cost + Σ limits.execution, calldata_floor_total)` capped at 2^24; state = Σ `limits.state`.
  - After execution, `remaining_gas = gas_limit − max(Σregular, Σstate)` using gas actually used.
  - Filling stops when `remaining_gas < 21,000`.
  
  So the count is `floor((limit − reservation) / used) + 1`.

## Alternative 1 (W1, `alt1-eip-8504.md`)

| # | Limit | Value | Stated in | Kind | Enforced at | Bound for 1-signature transactions |
|---|---|---|---|---|---|---|
| 1 | Block gas limit, `max(Σregular, Σstate)` | 200,000,000 | protocol: EIP-8037; frame rule in `alt2-eip-8141.md` "Block-level gas accounting" | C, B | import `levm/mod.rs:274-322` (`check_2d_gas_allowance`), overflow `:487`, `:519`, `:976`, `:1008`, header match `validation.rs:97`; builder `payload.rs:968`, `:996-1001`, `:1180`, `:1627`, `:1676-1680` | about 519,153 gas each, 385 transactions |
| 2 | `LEANSPHINCS_WITNESS_GAS` per distinct dependency | 495,360 | Constants; Gas Accounting, Witness Size | C | `transaction.rs:2565`, `:3084`, inside `mandatory_gas` `:3069` (both sides of the floor comparison) | at most 403 dependencies per block |
| 3 | `LEANSPHINCS_VERIFICATION_GAS`; proof frame `limits.execution == k × 3000` | 3,000 per triple | Constants; Constraints | C | `transaction.rs:3349-3350`; charged in full `vm.rs:2202-2217` | 3,000 gas per transaction |
| 4 | EIP-7934 block RLP size, witnesses included | 8,388,608 bytes | protocol: EIP-7934; "Block Body" | C, B | import `validation.rs:38-39`; builder `payload.rs:333`, `:1027-1040` | about 8,034 bytes each (about 291 transaction + 7,743 witness), about 1,044 transactions; not binding |
| 5 | EIP-7825 cap on `max(intrinsic + Σ limits.execution, floor)` | 16,777,216 | protocol: EIP-7825; Gas Accounting ("at most 33 distinct dependencies") | C | `vm.rs:2027-2032`. NOT ENFORCED at admission (`blockchain.rs:4230-4234`) or in `validate_static_constraints` | at most 33 dependencies per transaction |
| 6 | Cap on `max_gas()` at admission | 4,294,967,295 and head gas limit | client policy only | M | `blockchain.rs:4234`, `:4243` | not binding |
| 7 | `FRAME_TX_MAX_FRAMES` | 64 | EIP-8141 `MAX_FRAMES` | C | `transaction.rs:3245` | uses 3 frames |
| 8 | `MAX_DEPENDENCIES_PER_FRAME` | 256 | Constants; Constraints | C | `transaction.rs:3313` | uses 1 |
| 9 | `MAX_SIGS_PER_TX` (deduplicated) | 16, tunable `--mempool.max-sigs-per-tx` | Constants; Admission rule 3 | M | `blockchain.rs:3712` | uses 1 |
| 10 | `MAX_VERIFY_GAS`: prefix frame limits + signature-list costs; proof frames and witness checks excluded | 100,000, tunable | EIP-8141 Mempool; "Validation Prefix" | M | `transaction.rs:3788`, `blockchain.rs:4165`, `levm/mod.rs:3768` (proof frame skipped `vm.rs:3351`) | VERIFY frame limit at most 100,000 |
| 11 | `FRAME_TX_MAX_VERIFY_STATE_GAS` | 500,000 | EIP-8141 Mempool | M | `transaction.rs:3804` | none |
| 12 | One pending frame transaction per sender | 1 | EIP-8141 Acceptance Algorithm step 4 | M | `mempool.rs:751-776` | transactions per block at most distinct senders |
| 13 | One pending frame transaction per payer | 1 | EIP-8141 `MAX_PENDING_TXS_USING_NON_CANONICAL_PAYMASTER`; code applies it to every payer | M | `mempool.rs:1073`, `blockchain.rs:4587`, `levm/mod.rs:3717` | transactions per block at most distinct payers |
| 14 | Payer balance minus reservations ≥ `max_fee` | n/a | EIP-8141 Paymasters | M | `mempool.rs:1088` | each sender funded for `max_fee` |
| 15 | `MAX_TX_SIZE` on the transaction without witnesses | 131,072 bytes | client policy only | M | `blockchain.rs:3518`, `:4201` | about 288 bytes |
| 16 | Wrapper size, `MAX_TX_SIZE + proof_wrapper_overhead(16)` | 256,553 bytes (1,174,057 with blobs) | client policy only | M, P | `blockchain.rs:3631-3637`, `:3668`; `transaction.rs:517` | about 8,150 bytes |
| 17 | Pool size, by count | 10,000 | client policy only | M | `blockchain.rs:148`, `mempool.rs:1141`, `:628`, `:666` | not binding |
| 18 | Byte cap on pool or pooled witnesses | none | none stated | M | NOT ENFORCED (only a counter, `mempool.rs:257`, `:1383`) | n/a |
| 19 | Minimum tip | 1 wei | client policy only | M | `blockchain.rs:344`, `:4269` | n/a |
| 20 | Witness is exactly 7,740 bytes and valid; one per block dependency | n/a | "Satisfying a Dependency"; Block Validity | C, M | `dependency_witnesses.rs:27-36`, `:66`, `:72-75`; called at `blockchain.rs:813`, `:908`; admission `blockchain.rs:3732`. The length check is inside `leansphincs_verify` (`crates/common/crypto/leansphincs.rs:30`), whose body I did not read | n/a |
| 21 | Witnesses per block ≤ `gas_limit // LEANSPHINCS_WITNESS_GAS` | 403 | "Consensus Layer" (necessary condition) | C | NOT ENFORCED as its own check; follows from #20 count equality plus #1 and #2 | 403 |
| 22 | Witnesses per block by size | 1,083 | "Consensus Layer" | C | via #4 | 1,083 |
| 23 | eth/73 announcements per message; pending per peer | 4,096 | client policy only (the spec defines no messages) | P | `crates/networking/p2p/rlpx/eth/eth73/proof_wrappers.rs:39`, `:143`; `crates/networking/p2p/rlpx/connection/server.rs:2369` | n/a |
| 24 | eth/73 request and response | 256 hashes; 2 MiB soft; 4 MiB decode | client policy only | P | `proof_wrappers.rs:43`, `:48`, `:53`, `:192`, `:226`; `server.rs:3029-3031` | 256 wrappers per request |
| 25 | eth/73 peer hygiene | 2 unanswered requests; 4,096 undelivered; 16,384 remembered; 30 s timeout | client policy only | P | `server.rs:104`, `:109`; `proof_wrappers.rs:66`, `:73` | n/a |
| 26 | eth/73 offered only with `--blob-sampling`; wrappers fetched only when synced | n/a | client policy only | P | `server.rs:1436-1445`, `:2356` | no propagation between nodes otherwise |
| 27 | RLPx message size | 16,777,215 bytes | protocol: devp2p | P | `crates/networking/p2p/rlpx/connection/codec.rs:30` | block body fits |
| 28 | Engine API `dependencyWitnesses` count or size | none | "Engine API" states none | E | NOT ENFORCED at the API (`crates/networking/rpc/types/payload.rs:88`, `:193`); only the 256 MiB body limit `crates/networking/rpc/rpc.rs:695` | n/a |
| 29 | EIP-7928 access list items | 100,000 | protocol: EIP-7928 | C | `validation.rs:286`, `:324` | not binding |
| 30 | Builder gas ceiling default | 60,000,000 (`--builder.gas-limit`) | client policy only | B | `crates/common/types/constants.rs:6`, `payload.rs:226` | must be set to 200M |
| 31 | Build cut at `engine_getPayload` or 12 s | n/a | client policy only | B | `payload.rs:495`, `:963` | a short build window gives fewer transactions |

Two more A1 builder facts: it does not re-verify witnesses (it takes them from the pool, `payload.rs:1269`), and an explicit-list build cannot include a dependency transaction.

## Alternative 2 (W2, `alt2-eip-8141.md`)

| # | Limit | Value | Stated in | Kind | Enforced at | Bound for 1-signature transactions |
|---|---|---|---|---|---|---|
| 1 | Block gas limit | 200,000,000 | "Block-level gas accounting"; EIP-8037 | C, B | `levm/mod.rs:274-322`, `:487`, `:519`; `validation.rs:97`; builder `payload.rs:955`, `:984-988`, `:1150`, `:1535`, `:1588` | 513,009 gas each, 389 transactions |
| 2 | Calldata floor on claim and proof bytes | 64 gas per byte; 7,804 bytes = 499,456 | "Gas Accounting" | C | `transaction.rs:2613`, `:2776`; settlement `vm.rs:2935` | the floor is the charge |
| 3 | `LEANSPHINCS_VERIFIER` gas; frame charged its full limit | 13,200 (+100 warm access, so limit ≥ 13,300) | "Verifier Precompiles" | C | `transaction.rs:2347`; `crates/vm/levm/src/precompiles.rs:1402`, input length 7,804 at `:1383`, `:1406`; `vm.rs:2094` | absorbed by the floor |
| 4 | EIP-7934 block RLP size | 8,388,608 bytes | protocol: EIP-7934 | C, B | `validation.rs:38-39`; `payload.rs:321`, `:1001-1010` | about 7,954 bytes each, about 1,054 transactions; not binding |
| 5 | EIP-7825 cap | 16,777,216 | Constraints (static) | C | `vm.rs:1932-1937`. NOT ENFORCED at admission (`blockchain.rs:3958` uses 4,294,967,295) or in `validate_static_constraints` | at most 33 leanSPHINCS proof frames per transaction |
| 6 | Cap on `max_gas()` at admission | 4,294,967,295 and head gas limit | client policy only | M | `blockchain.rs:3958`, `:3967` | not binding |
| 7 | `FRAME_TX_MAX_FRAMES` | 64 | Constants | C | `transaction.rs:2875` | uses 3 |
| 8 | Proof frame rules: lead the list, state 0, data ≥ 64 bytes, key non-zero | n/a | Constraints | C | `transaction.rs:2922-2955` | n/a |
| 9 | Proof-frame count or proof length | none beyond #5 and #7 | none stated | n/a | none | n/a |
| 10 | `MAX_VERIFY_GAS`, proof frame limits included | 100,000, tunable | Mempool Constants; Structural Rule 6 | M | `blockchain.rs:3893`, `transaction.rs:3358-3359`, `levm/mod.rs:3768` | VERIFY limit at most 86,700; at most 7 leanSPHINCS proofs per pooled transaction |
| 11 | `FRAME_TX_MAX_VERIFY_STATE_GAS` | 500,000 | Mempool Constants | M | `transaction.rs:3375` | none |
| 12 | One pending frame transaction per sender | 1 | Acceptance Algorithm step 4 | M | `mempool.rs:681-706` | at most distinct senders |
| 13 | One pending frame transaction per payer | 1 | `MAX_PENDING_TXS_USING_NON_CANONICAL_PAYMASTER`; the spec exempts default-code sponsors, the code does not | M | `mempool.rs:973`, `blockchain.rs:4311`, `levm/mod.rs:3717` | at most distinct payers |
| 14 | Payer balance minus reservations ≥ `max_fee` | n/a | Paymasters | M | `mempool.rs:988` | n/a |
| 15 | `MAX_TX_SIZE`, signature inside the transaction | 131,072 bytes | client policy only | M | `blockchain.rs:3479`, `:3925` | about 7,951 bytes; at most 16 leanSPHINCS proofs by size |
| 16 | Pool size by count; no byte cap | 10,000 | client policy only | M | `blockchain.rs:143`, `mempool.rs:1041` | not binding |
| 17 | Minimum tip | 1 wei | client policy only | M | `blockchain.rs:339`, `:3993` | n/a |
| 18 | Claim verified at admission before state is read | n/a | Acceptance Algorithm step 5 | M | `blockchain.rs:3903`, `vm.rs:829` | n/a |
| 19 | Gossip: frame transactions announced by hash only | 4,096 hashes per message; 256 per request; 2 MiB served; 4 MiB decode | Networking; devp2p; client policy | P | `crates/networking/p2p/tx_broadcaster.rs:35`, `:325`; `crates/networking/p2p/rlpx/connection/server.rs:2633`; `crates/networking/p2p/rlpx/eth/transactions.rs:36`, `:43`, `:296` | about 263 transactions per response |
| 20 | RLPx message size | 16,777,215 bytes | protocol: devp2p | P | `codec.rs:30` | n/a |
| 21 | Engine API | no new field; 256 MiB body | none stated | E | `crates/networking/rpc/rpc.rs:695` | n/a |
| 22 | Per-block limit on proofs or signatures | none | none stated | n/a | none | n/a |

Rows 29–31 of the A1 table apply unchanged (W2 lines: `payload.rs:482`, `:950`).

## Alternative 3 (W3, `alt3-signature-list.md`, which defers "the wrapper, the gas" to `eip-8288.md`)

"= A1" means the same file and line as the A1 table.

| # | Limit | Value | Stated in | Kind | Enforced at | Bound for 1-signature transactions |
|---|---|---|---|---|---|---|
| 1 | Block gas limit | 200,000,000 | protocol: EIP-8037 | C, B | = A1 #1 | about 515,534 gas each, 387 transactions |
| 2 | `LEANSPHINCS_WITNESS_GAS` per distinct dependency | 495,360 | neither `alt3-signature-list.md` nor `eip-8288.md`; taken from `alt1-eip-8504.md` | C | `transaction.rs:2559`, `:3088`, `:3073` | at most 403 per block |
| 3 | Cost per LEANSPHINCS signature-list entry, in mandatory gas | 3,000 | `eip-8288.md` `LEANSPHINCS_VERIFICATION_GAS` | C | `transaction.rs:2599`, `:2922` | 3,000 gas |
| 4 | EIP-7934 block RLP size, witnesses included | 8,388,608 bytes | protocol: EIP-7934 | C, B | = A1 #4 | about 7,925 bytes each (about 182 + 7,743), about 1,058 transactions; not binding |
| 5 | EIP-7825 cap | 16,777,216 | protocol: EIP-7825 | C | `vm.rs:2037-2042`. NOT ENFORCED at admission (`blockchain.rs:4234`) | at most 33 dependencies per transaction |
| 6 | `FRAME_TX_MAX_FRAMES` | 64 | EIP-8141 | C | `transaction.rs:3249` | uses 2 |
| 7 | LEANSPHINCS entry shape: 32-byte key, empty signature | n/a | "Structure" | C | `transaction.rs:3289-3300`, `vm.rs:954-961` | n/a |
| 8 | Signature-list length | none | none stated; `eip-8288.md` `MAX_DEPENDENCIES_PER_FRAME` = 256 has no counterpart | n/a | NOT ENFORCED (bounded only by #5, #9, #10) | n/a |
| 9 | `MAX_SIGS_PER_TX` | 16, tunable | `eip-8288.md` Constants | M | `blockchain.rs:3712` | uses 1 |
| 10 | `MAX_VERIFY_GAS`: prefix frame limits + 3,000 per LEANSPHINCS entry; witness checks not counted | 100,000, tunable | "What 8141 actually has to do" | M | `transaction.rs:3754-3755`, `blockchain.rs:4165`, `levm/mod.rs:3768` | VERIFY limit at most 97,000 |
| 11 | `FRAME_TX_MAX_VERIFY_STATE_GAS` | 500,000 | EIP-8141 | M | `transaction.rs:3771` | none |
| 12 | One per sender; one per payer; payer reservation | 1; 1 | EIP-8141 | M | = A1 #12–14 | at most distinct senders and payers |
| 13 | `MAX_TX_SIZE`; wrapper cap; pool size; no byte cap; minimum tip | 131,072; 256,553; 10,000; none; 1 wei | client policy only | M | = A1 #15–19 | transaction about 180 bytes |
| 14 | Witness validity and count; no explicit per-block witness cap | n/a | from `alt1-eip-8504.md` transport | C | = A1 #20–22 | 403 by gas, 1,083 by size |
| 15 | `MAX_DEPENDENCY_PROOF_BYTES` | 1,048,576 | `eip-8288.md` Block Validity Rule 2 | C, E | NOT ENFORCED: no dependency proof exists; the body carries raw witnesses | would cap raw signatures at 135 per block; blocks will carry about 2.86 MiB of witnesses |
| 16 | `dependency_proof_gas` | 30,000 per triple | `eip-8288.md` Gas Accounting | C | NOT ENFORCED; the code charges 495,360 per dependency instead | value differs |
| 17 | eth/73, RLPx, Engine API | n/a | n/a | P, E | = A1 #23–28 | n/a |

## Spec constants against code

**`alt1-eip-8504.md` (A1).** All seven constants have identical values in W1: `PROOF_FRAME_MODE` 4, `LEANSPHINCS_SCHEME` 0x10, `MAX_DEPENDENCIES_PER_FRAME` 256, `LEANSPHINCS_VERIFICATION_GAS` 3000, `LEANSPHINCS_SIGNATURE_SIZE` 7740, `LEANSPHINCS_WITNESS_GAS` 495360, `MAX_SIGS_PER_TX` 16.
- Stated limit with no dedicated check: "the list has at most `gas_limit // LEANSPHINCS_WITNESS_GAS` items".
- Stated limits enforced indirectly: "1,083 is an upper bound" (through EIP-7934) and "at most 33 distinct dependencies per transaction" (through the VM cap).
- Code limits with no spec counterpart: the wrapper size cap, every eth/73 number, `MAX_TX_SIZE`, pool size, the per-payer cap of 1, and the absence of any Engine API bound.

**`alt2-eip-8141.md` (A2).** Matching values: `FRAME_TX_INTRINSIC_COST` 12000, `FRAME_TX_PER_FRAME_COST` 475, `MAX_FRAMES` 64, verifier gas 3000 / 6900 / 13200, `TX_VALUE_COST` 6000, token costs 4 and 16, `MAX_VERIFY_GAS` 100,000, `MAX_VERIFY_STATE_GAS` 500,000, `MAX_PENDING_TXS_USING_NON_CANONICAL_PAYMASTER` 1.
- Differences:
  - Verifier addresses are "TBD" in the spec; the code uses 0x12, 0x13, 0x14 (`transaction.rs:2331-2339`).
  - The canonical paymaster is not implemented.
  - The per-payer cap has wider scope than the spec gives it.
  - The EIP-7825 cap is not a static or admission check.
  - The code also prices EIP-8250 nonce calldata (2 bytes: +128 gas on the floor, +32 on the standard side). The spec's floor for this transaction is 512,881; the code's is 513,009.
- Code limits with no spec counterpart: `FRAME_TX_MAX_NONCE_KEYS` 16, `FRAME_TX_MAX_RECENT_ROOT_REFERENCES` 16, frame gas limits ≤ 2^63−1, `MAX_TX_SIZE`, pool size, gossip caps.

**`alt3-signature-list.md` (A3).** It defines no numeric constant. Its one stated limit is "within `MAX_VERIFY_GAS`", which is implemented. Of the `eip-8288.md` constants it refers to:
- Implemented with the same value: `LEANSPHINCS_SCHEME` 0x10, `LEANSPHINCS_VERIFICATION_GAS` 3000, `MAX_SIGS_PER_TX` 16.
- Implicit: `MAX_LEANSIG_DEPS_PER_WRAPPER` 16 (a wrapper carries one transaction).
- No counterpart: `MAX_DEPENDENCIES_PER_FRAME` 256, `LEANSTARK_SCHEME`, `LEANSTARK_VERIFICATION_GAS` 30000, `MAX_STARKS_PER_TX`, `MAX_LEANSTARK_DEPS_PER_WRAPPER`, `AGGREGATION_INTERVAL` 1000 ms, `MAX_DEPENDENCY_PROOF_BYTES` 1 MiB, `AGGREGATED_VK`, `DEPS_HASH`.
- Code with no counterpart in either text: `LEANSPHINCS_WITNESS_GAS` 495,360, `LEANSPHINCS_SIGNATURE_SIZE` 7740, the body witness list and its header hash, eth/73 caps, the wrapper cap.

## Summary: what binds first at 200M

Assumptions: self-paying senders, one transaction each, no value moved, frame gas limits as in the sender tool and the W2 end-to-end test. Cold account access is 3,000, so the VERIFY and SENDER frames use roughly 3,300 gas together (estimate). A value-moving frame adds 6,000 (`TX_VALUE_COST`).

**A1** — frames VERIFY (64-byte data), PROOF (96 bytes), SENDER:
- mandatory = 12,000 + 3 × 475 + 495,360 = 508,785
- data cost about 1,080, so intrinsic about 509,865
- floor = 508,785 + 64 × (64 + 96 + 2) = 519,153
- standard path about 509,865 + 3,000 + 3,300 = 516,165, below the floor, so used = 519,153
- reservation = 509,865 + 103,000 = 612,865
- 385 transactions (385 × 519,153 = 199,873,905; 126,095 left); about 3.09 MB
- with value: 525,153 each, 380 transactions
- Stated but not enforced: the explicit per-block witness count bound; the EIP-7825 cap at admission; any Engine API bound on `dependencyWitnesses`; any byte cap on pooled witnesses.

**A2** — frames PROOF (7,804-byte data, limit 13,300), VERIFY, SENDER:
- mandatory = 13,425
- floor = 13,425 + 64 × 7,806 = 513,009
- standard path about 13,425 + 124,512 + 16,600 = 154,537, so the floor binds
- the W2 test asserts `gas_used == calldata_floor_total()` for this shape
- reservation = used = 513,009
- 389 transactions (389 × 513,009 = 199,560,501); about 3.09 MB
- with value: 519,009 each, 385 transactions
- Stated but not enforced: the EIP-7825 cap as a static or admission rule; the canonical paymaster and the default-code sponsor exemption.

**A3** — frames VERIFY (32-byte data), SENDER; one entry `[0x10, key, "", ""]`:
- mandatory = 12,000 + 2 × 475 + 3,000 + 495,360 = 511,310
- intrinsic about 511,982
- floor = 511,310 + 64 × 66 = 515,534
- standard path about 515,280, within a few hundred gas of the floor either way
- reservation = 511,982 + 100,000 = 611,982
- 387 transactions (387 × 515,534 = 199,511,658); about 3.07 MB
- with value: 521,534 each, 383 transactions
- Stated but not enforced: `eip-8288.md`'s `MAX_DEPENDENCY_PROOF_BYTES` (1 MiB) and `dependency_proof_gas` (30,000 per triple); no cap on signature-list length; the EIP-7825 cap at admission; any Engine API bound.

**Practical limits that can bind before gas in a test run**
- Fewer than about 390 distinct funded senders or payers (the per-sender and per-payer rules).
- A builder gas ceiling left at 60M.
- A short window between forkchoice update and `engine_getPayload`.
- For A1 and A3 across several nodes: eth/73 is offered only with `--blob-sampling`.
