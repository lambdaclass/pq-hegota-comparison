Read-only investigation done; no files touched, nothing built or run. All conclusions come from reading code; nothing was executed.

**Bottom line:** the only baseline path that migrates an existing key-derived EOA is one type-4 transaction (self-authorization, `to == sender`) whose delegate code writes slot 0 and runs `SETCODEFROM(template)`. No existing test covers that combination, so the first run of your test is the first evidence for it.

## Baseline versus worktree HEAD

Line numbers are HEAD (what is on disk in the worktree) unless marked "baseline".

- **Identical to `c9d292a49`:** `opcode_handlers/system.rs`, `gas_cost.rs`, `validation_observer.rs`, `utils.rs`, `hooks/default_hook.rs`, `db/gen_db.rs`, `opcodes.rs`, `execution_handlers.rs`, `crates/common/constants.rs`, `crates/common/types/block_access_list.rs`, `fixtures/genesis/*`, and every test file cited below.
- **`crates/vm/levm/src/vm.rs`:** differs only by four EIP-8504 proof-frame hunks. Baseline line = HEAD for lines up to 2195, HEAD − 24 for 2220–2295, HEAD − 30 for 2302–3345, HEAD − 49 for 3365–3395, HEAD − 55 from 3402 on.
- **`opcode_handlers/frame_tx.rs`:** one added `FrameMode::Proof` arm at 703–707.
- **`crates/common/types/transaction.rs`:** HEAD adds proof frames (mode 4), which the prefix matching skips. Otherwise the frame code is the same. Baseline positions: `compute_sig_hash` 2496, `validate_static_constraints` 2831, `validation_prefix` 3067, `validate_prefix_structure` 3178, `PrefixShape` 3348.
- **`crates/blockchain/blockchain.rs`:** `validate_transaction_inner` exists only on the branch. At baseline the same body is `validate_transaction` (baseline 3811). The EIP-3607 block is textually identical: HEAD 4330–4372 = baseline 4058–4100.
- **`crates/vm/backends/levm/mod.rs`:** one test-only line changed, after everything cited.

## a. EIP-7702 at Hegota

- **Smallest example to copy:** `test/tests/blockchain/eip7702_zero_transfer_tests.rs`.
  - `sign_auth_tuple` (80–108), `create_eip7702_tx` (131–153), `build_block` (61–78), `run_scenario` (155–230).
  - The same helpers are duplicated in `eip7702_revert_authority_tests.rs:111–139, 167–189`.
- **Crates:**
  - Transaction: `ethrex_l2_rpc::signer::{LocalSigner, Signable, Signer}`, then `tx.sign_inplace(&signer).await` (impl for `EIP7702Transaction` at `crates/l2/networking/rpc/signer.rs:301`).
  - Authorization tuple: `secp256k1::{Message, SECP256K1, SecretKey}` with `sign_ecdsa_recoverable`. The digest is `keccak(0x05 || rlp((U256 chain_id, address, nonce)))`, using `ethrex_rlp::encode::RLPEncode` and `ethrex_common::utils::keccak`. `y_parity` is the recovery id; `r` and `s` come from the compact signature.
- **Hegota differences:** those tests use `execution-api.json` and `slot_number: None`. The Hegota tests use `l1-hegota.json` (chain id 9, gas limit 25,000,000) and `slot_number: Some(1)` (`eip8298_tests.rs:165`).
- **Nonce rule when authority == sender:** the tuple nonce must be `tx.nonce + 1`.
  - The sender nonce is bumped at `default_hook.rs:119`, before `validate_type_4_tx` at `:168`.
  - The check is `utils.rs:431`; a mismatching tuple is skipped silently.
  - Pinned by `test_set_delegation_self_sponsored_no_account_write_amsterdam` (`test/tests/levm/eip8037_tests.rs:2078`).
  - Pitfall: with a wrong nonce the transaction still succeeds as a no-op self-call, so assert the code hash, not the receipt.
- **`to == sender` with calldata:** yes, the delegate's code runs in the sender's storage context in the same transaction.
  - Authorizations are applied first; the recipient's delegation is then resolved post-auth (`default_hook.rs:223`).
  - `set_bytecode_and_code_address` (`default_hook.rs:935`) sets `code_address` and bytecode to the delegate, while `current_call_frame.to` stays the sender.
  - The simple-transfer fast path is excluded for transactions with an authorization list (`vm.rs:3608`).
  - `SENDER_NOT_EOA` checks the pre-transaction code (`default_hook.rs:144–148`), so it does not fire.
  - No test in `test/tests` exercises this shape. The two blockchain tests use a different key as authority and a codeless `to`.

## b. EIP-8298 `SETCODEFROM` (0xA7)

Handler: `crates/vm/levm/src/opcode_handlers/system.rs:851–909`. Hegota only (`opcodes.rs:681`).

- **Who and on what:** any executing code may run it; there is no caller or owner check. It acts on `vm.current_call_frame.to`, the execution-context address, including under DELEGATECALL and 7702-delegated execution (doc comment 851–857).
- **Halts:**
  - static context → `ExceptionalHalt::OpcodeNotAllowedInStaticContext`;
  - current account in `SYSTEM_CALL_CONTRACTS` (`crates/common/constants.rs:70`) → `CodeChangeInSystemContract`.
- **Restrictions on `source` (886–889):**
  - its code hash must not be the empty hash (this covers nonexistent accounts);
  - the first byte of its own code must not be 0xEF, so a 7702-delegated source is invalid and delegation is not followed;
  - it must not have been created in this transaction.
  - An invalid source pushes 0 and continues, with the source charge already paid. A valid one pushes 1.
- **Effect:** `adopt_account_code` (`db/gen_db.rs:1047`) only sets `info.code_hash` to the source's hash.
  - There is no condition on what the current account's code was.
  - For an EOA holding `0xef0100||delegate`, the designator is replaced by the source's real code hash.
  - The running frame keeps executing the delegate code it loaded.
- **Under a 7702 delegation:** it works by code reading, because the top-level frame has `to = EOA`. No execution test covers it.
- **Gas (`gas_cost.rs:955–969`):**

| Case | Regular gas |
|---|---|
| Valid cold source, hash changes | 12,200 (3,000 + 100, then 100, then 9,000) |
| Valid warm source, hash changes | 9,300 |
| Invalid cold source | 3,100 |

  EIP-8037 state gas: none. The handler never calls `increase_state_gas`.
- **Existing tests:**
  - `test/tests/blockchain/eip8298_tests.rs`:
    - `adoption_of_code_deployed_earlier_in_the_block_imports_on_every_path` (200): two contracts adopt code and the block imports on the parallel, sequential and plain paths.
    - `parallel_path_rejects_an_adoption_recorded_as_bytecode` (250).
  - `test/tests/levm/eip8298_tests.rs`:
    - `adoption_is_recorded_as_a_code_hash_and_carries_the_code` (148);
    - `creation_that_adopted_deploys_the_adopted_code` (186);
    - `system_contract_cannot_adopt` (210).
- **EOA + 7702 + SETCODEFROM:** no execution test combines them. The only trace is the BAL-recorder unit test `last_code_change_of_the_tx_decides_the_form` (`crates/common/types/block_access_list.rs:2750`). It proves that a delegation followed by an adoption in one transaction is recorded as an adoption (hash form), at recorder level only.

## c. EIP-8141 default code

`execute_default_code`: `frame_tx.rs:689–709`. `execute_default_verify`: 711–758.

- **When it runs:**
  - Block execution: only for a VERIFY frame whose resolved target is not a precompile, has no code and has no delegation (`vm.rs:2382`, call at 2577).
  - Prefix simulation: for any frame whose target has no code and no delegation (`vm.rs:3454`).
  - SENDER, DEFAULT and ASSERT frames return success as a no-op.
- **What VERIFY does:**
  - It fails if the frame's allowed scope (flags bits 0–1) is 0.
  - It fails if the scope includes execution and the target is not `tx.sender`.
  - It reads `signatures[0]` when the scope includes execution, otherwise `signatures[1]`.
  - That entry must be scheme `SECP256K1` (1) only, with an empty `msg` and a resolved signer equal to the target. P256 and ARBITRARY are not accepted.
  - It then calls `apply_approve` with the frame's whole allowed scope.
  - It reads no frame data and does no in-frame cryptography.
- **Signature validation:** done up front for the whole list by `validate_frame_signatures` (`vm.rs:837`). A secp256k1 entry is 65 bytes `v||r||s`, with `v` in {0,1}, low-s, and the recovered address equal to `signer.unwrap_or(sender)`.
- **Frame shapes:**
  - self-paying EOA: `[VERIFY(flags 0x03, target sender)]` with `signatures[0]` from the sender's key;
  - sponsored: `[VERIFY(0x02, sender), VERIFY(0x01, payer)]`.
- **Existing tests:** there is no baseline Blockchain-level test of a codeless EOA authorizing by secp256k1. The smallest LEVM-level ones:
  - `test/tests/levm/eip8250_tests.rs`, mod `key_zero_from_a_fresh_sender` (587): `key_and_address` (596), `sign` (603), `sponsored_tx_from_nowhere` (619), test `the_approving_frame_pays_account_creation` (655).
  - `test/tests/levm/eip8141_tests.rs`, mod `default_code_sig_index_tests` (3978, `run_payment_only_default_code` at 4023).
- **How they build and sign:**
  - Put a placeholder 65-byte secp256k1 entry in `signatures`, because `compute_sig_hash` commits to the signer and the signature length (transaction.rs 2878).
  - Sign the hash with `k256::ecdsa::SigningKey::sign_prehash_recoverable`.
  - Write `[recovery_id, r, s]`, then reset `inner_hash` and `cached_canonical`.
- **Pool → build → import harness:** copy `test/tests/blockchain/frame_blob_tx_tests.rs` (its sender has code). `test/tests/blockchain/eip8504_tests.rs` has key and sign helpers but is branch-only.

## d. Deploy frames

- **What it is:** a mempool-policy notion only. It is the DEFAULT-mode frame leading the prefix in shapes `DeploySelfVerify` and `DeployOnlyVerifyPay` (transaction.rs 3526–3620, `PrefixShape` 3817).
  - `validate_prefix_structure` (3641) constrains it to: first in the prefix, DEFAULT mode, no atomic-batch flag, at most one. Its target and data are unconstrained.
  - At block execution it is an ordinary DEFAULT frame: a non-static call from ENTRY_POINT to `target.unwrap_or(sender)`. No protocol step installs code.
  - In simulation it alone may SSTORE to the sender's storage and CREATE/CREATE2 (`vm.rs:3946`, `3963`).
  - After simulation the sender must have non-empty code, or admission fails with `DeployInstalledNoCode` (`crates/vm/backends/levm/mod.rs:3753`).
  - There is no SETDELEGATE opcode (`validation_observer.rs:13–21`).
- **Existing key-derived EOA:** it cannot install code there.
  - CREATE and CREATE2 addresses cannot equal a key-derived address.
  - `SETCODEFROM` acts on the current account, which needs code already running at the sender. A DEFAULT frame to a codeless sender runs nothing.
  - It only does something if the sender is already 7702-delegated, which is the 7702 + SETCODEFROM path anyway.

## e. 7702-delegated sender in a frame transaction

- **Block execution:** yes, the VERIFY frame runs the delegate's code, not the default code.
  - `eip7702_peek_delegation` at `vm.rs:2320–2345`.
  - `runs_default_verify_code` requires `delegation.is_none()` (2382).
  - The frame is built with `to = sender`, `code_address = delegate` (2437–2455, 2610–2633).
  - APPROVE's check `current_call_frame.to == frame target` therefore holds (`frame_tx.rs:219–222`).
- **Public mempool:** admissible by code reading.
  - Simulation resolves the delegation the same way (`vm.rs:3407`).
  - The `CallToNonexistentOrDelegated` rule fires only for CALL-family and EXTCODE* opcode targets, and exempts `target == sender` before the delegation test (`vm.rs:3984–4014`).
  - Nothing checks the frame's own target, and the EIP-3607 gate skips frame transactions.
- **Test coverage:** only the decision table is tested (`eip8141_tests.rs:2081`). Admission of a delegated sender is untested.

## f. Sender-has-code rules

- **(1) Frame transaction from a sender with real code: accepted.**
  - Mempool: the EIP-3607 block is guarded by `!is_frame_tx` (blockchain.rs 4347).
  - VM: `execute` branches to `execute_frame_tx` before the default hook (`vm.rs:1757`, comment 1985–1991), so `validate_sender` never runs.
  - Proven by `frame_blob_tx_tests.rs:120` (pool, build, import) and `mempool_tests.rs:746`.
- **(2) Type-2 transaction from the old key after SETCODEFROM: rejected.**
  - Mempool: `MempoolError::SenderIsContract` (blockchain.rs 4369; `crates/blockchain/error.rs:97`).
  - VM: `TxValidationError::SenderNotEOA(Address)` (`default_hook.rs:144–148`, `825–830`; `errors.rs:96`), which makes a block containing it invalid.
  - No test asserts either variant.

## g. Validation-prefix simulation

- **SLOAD of the sender's own storage in a VERIFY frame targeting the sender: allowed.**
  - `validation_check_sload` (`vm.rs:3917`) compares the frame's `to` with the sender.
  - The slot is recorded in `touched_sender_slots`.
  - Any other account's storage gives `StorageReadNonSender`.
- **Banned opcodes (`check_validation_banned_opcode`, `vm.rs:3842`):**
  - GASPRICE 3A, BLOCKHASH 40, COINBASE 41, NUMBER 43, PREVRANDAO 44, GASLIMIT 45, BASEFEE 48, BLOBBASEFEE 4A, INVALID FE, SELFDESTRUCT FF, BALANCE 31, SELFBALANCE 47;
  - TIMESTAMP 42, except inside EXPIRY_VERIFIER;
  - SLOTNUM 4B, except in the recent-root frame;
  - CALLCODE F2, outside the deploy frame;
  - GAS 5A, unless the next opcode is a *CALL.
  - ORIGIN, BLOBHASH, TLOAD and TSTORE are not banned; `docs/eip-8141.md:905` is stale on this.
- **Other rules that `SLOAD(0)` + compare + `JUMPI` + `APPROVE` could trip:**
  - Use REVERT, not INVALID, on the failure branch. Any reverted prefix frame fails admission.
  - APPROVE must use scope 3 with frame flags exactly 0x03, or admission fails with "did not establish a payer".
  - The VERIFY frame is static, so SSTORE, LOG and SETCODEFROM halt.
  - Prefix frame `gas_limit`s plus signature cost must not exceed 100,000; prefix `limits.state` must not exceed 500,000; no VERIFY frame may follow the prefix.
  - The sender's head balance must be at least `max_fee`, which is the reservation ceiling (blockchain.rs ~4575), not just `max_cost`.
  - One pending frame transaction per sender.
  - Simulation runs on the canonical head, so `forkchoice_update` to the migration block first.

## h. Gas for the migration transaction

1,000,000 is ample. My estimate from the constants is about 181,000 (not measured):

| Item | Gas |
|---|---|
| Intrinsic (12,000 base + up to 512 calldata + 7,816 per authorization; recipient charge is 0 when `to == sender`) | ~20,300 |
| AUTH_BASE state gas (23 × 1530; self-sponsored, so no NEW_ACCOUNT or ACCOUNT_WRITE) | 35,190 |
| Delegate cold access | 3,000 |
| SSTORE regular (2,100 + 10,000) | 12,100 |
| SSTORE state (64 × 1530) | 97,920 |
| SETCODEFROM | 12,200 |

- **Constants:** `gas_cost.rs:208–217`; `cost_per_state_byte` is pinned to 1530.
- **Funding for non-frame transactions:** a single `gas_limit`.
  - `add_intrinsic_gas` (`utils.rs:530–600`, reservoir at 573–590) carves a reservoir only from gas above the 16,777,216 regular cap. At 1,000,000 the reservoir is 0.
  - `increase_state_gas` (`vm.rs:1276–1317`) then spills state charges into `gas_remaining`.
  - Per-frame isolated state budgets apply only to frame transactions.

## (1) Recommended minimal recipe

**Genesis (`l1-hegota.json`):**
- Fund the EOA.
- Install TEMPLATE and MIGRATOR as contracts with nonce 1, as `eip8298_tests.rs:65–75` does.
- TEMPLATE must pre-exist and must not start with 0xEF.

**TEMPLATE, the validation code (17 bytes):** `5F 35 5F 54 14 60 0B 57 5F 5F FD 5B 60 03 5F 5F AA`
- `CALLDATALOAD(0) == SLOAD(0)` → `JUMPI 0x0B`, else `REVERT(0,0)`.
- At 0x0B: `JUMPDEST; PUSH1 3; PUSH0; PUSH0; APPROVE`.
- In a VERIFY frame the calldata is the frame's `data` (`vm.rs:2619`, `3480`), so the "declared key" is the first 32 bytes of the frame data. Swap `5F 35` for your own claim opcode later.
- It approves when slot 0 and the data are both zero, which is fine after migration.

**MIGRATOR, the delegate (36 bytes):** `60 00 35 60 00 55 73 <TEMPLATE address, 20 bytes> A7 60 22 57 5F 5F FD 5B 00`
- `SSTORE(0, CALLDATALOAD(0))`, then `SETCODEFROM(TEMPLATE)`, reverting if it returns 0.
- Minimal variant as in existing tests: `… A7 50 00`.
- Outside a test it should also require CALLER == ADDRESS. If execution reverts, the delegation persists and anyone could call it.

**Tx 1 (type 4), signed by the EOA key:**
- `nonce n`, `to = EOA`, `data` = the 32-byte key, `gas_limit 1_000_000`.
- `authorization_list = [sign_auth_tuple(chain_id, MIGRATOR, n + 1, eoa_sk)]`.
- Add to pool, build with `slot_number: Some(1)`, `add_block`, `forkchoice_update`.
- Assert: code hash == keccak(TEMPLATE), slot 0 == key, nonce == n + 2.

**Tx 2 (type 0x06):**
- `FrameTransaction { chain_id, nonce_keys: [], nonce_seq: n + 2, sender: EOA, signatures: [], max_fee ≤ balance, … }`.
- `frames: [Frame { mode: Verify, flags: 0x03, target: Some(EOA), gas_limit: 50_000, state_gas_limit: 0, value: 0, data: key }]`. `frame_blob_tx_tests.rs` uses `FRAME_TX_MAX_VERIFY_STATE_GAS` for the state limit; either works.
- Add to pool, build, import.

**Optional:** a type-2 transaction from the old key should now fail with `SenderIsContract`.

## (2) Primitives that cannot migrate an existing EOA

- **Default code:** installs nothing. It is only the secp256k1 authorization path for codeless accounts.
- **Deploy frames:** no install primitive, and CREATE/CREATE2 cannot target a key-derived address (see d).
- **`SETCODEFROM` alone:** it needs code already executing at the EOA's address.
- **EIP-7702 alone:** it makes delegate code run, but the secp256k1 key stays in control. `validate_sender` and the mempool both accept delegated senders, so the old key can still transact and re-delegate.
- Hence 7702 as bootstrap plus `SETCODEFROM` is the only path.

## (3) Not established by reading; check by running

- A type-4 transaction with self-authorization and `to == sender` executes delegate code in the same transaction through pool, build and import at Hegota.
- `SETCODEFROM` in a 7702 context replaces the designator, and the block imports on every path. BAL form checks (`code_adopters`, `adopted_codes`) are only unit-tested for delegation followed by adoption.
- Pool admission and inclusion of the frame transaction whose sender code does `SLOAD(0)`. Only LEVM observer tests cover SLOAD on the sender.
- The `SenderIsContract` and `SenderNotEOA` rejections, which no test asserts.
- Admission of a still-delegated sender (e).
- The ~181,000 gas estimate and the 50,000 verify limit.
- The `slot_number` to pass for the second block. I did not verify how it is validated.
