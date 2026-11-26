# Alternative 4, milestone 1: decision log

Branch `eip-8141-segregated-claims` of ethrex (worktree
`~/Repositories/lambdaclass/ethrex-wt/eip-8141-segregated-claims`), started from the Alternative 1
branch at `897a4fc9e`. The proposal is `specs/alt4-eip-8141.md` ("the declarative-claims proposal
for EIP-8141").

Each entry gives what the proposal says or leaves open, then what was chosen and why. The same
list is in the branch, in `docs/eip-8141-declarative-claims.md`, under "Decisions beyond the
proposal"; the entry numbers match.

Four entries came out of the work rather than out of a gap seen while reading:

- **Entry 16** (the header commitment is checked with the witnesses). The first version relied
  on the body validation for rule 2. A test that imported a block with a wrong commitment showed
  that `add_block` does not run the body validation, so the rule moved into the claim check.
- **Entry 18** (the work of the claim check). Found while writing the list of ambiguities: with
  the checks in the order the proposal gives them, a block could name a claim with any
  `gas_limit` below 2**64 on a verifier that loops, and the node would run it before any gas
  rule applied. The bound and its test were added then.
- **Entry 26** (a transaction that cannot fit any block). The check was written with the pool
  and had no test until the decisions were compared with the tests; the test was added in a
  commit of its own. Working out when it can trigger also showed that
  `MAX_CLAIM_WITNESS_BYTES` cannot bind (see the ambiguities).
- **Entry 27** (size of a pooled transaction). The first commit checked the transaction body
  against `MAX_TX_SIZE` and each witness against its claim, and had no cap on the pooled
  representation as received, which the starting branch had on its wrapper. A review of that
  commit pointed it out. The cap was restored in a commit of its own, with tests at the pool's
  entry, at the RPC decode and in the peer-to-peer messages and handlers. Of its terms, the
  transaction's cap is node policy and the witnesses' allowance is derived from the proposal
  (`MAX_CLAIMS`, each claim's resolved witness length, `MAX_CLAIM_WITNESS_BYTES`). Neither
  this branch nor the starting one limits the witness bytes the pool holds in total.

## Decisions

### Transaction

1. **Verifier addresses.** The proposal leaves the three addresses to be determined, "analogous
   to `ENTRY_POINT`", outside the precompile range and outside the range EIP-7587 reserves.
   ethrex uses `0x…ab`, `0x…ac` and `0x…ad`, the three addresses after `ENTRY_POINT` (`0x…aa`).
   They meet both conditions and nothing else uses them.
2. **Nonce.** The proposal's `tx_body` has one `nonce`. ethrex implements EIP-8250, so the body
   has `nonce_keys` and `nonce_seq` in its place, and both hashes cover them.
3. **Frame modes.** The proposal accepts modes 0 to 2. ethrex also keeps EIP-7906's `ASSERT`
   (3). Mode 4 is reserved again and a transaction that uses it is invalid.
4. **Integer widths.** The proposal bounds `chain_id` at 2**256 and a frame's gas at 2**64.
   ethrex keeps the widths it had: `chain_id` is a `u64` and a frame's gas limits are at most
   2**63 - 1. A claim's `gas_limit` and `witness_len` are `u64`, as the proposal bounds them.
5. **EIP-7825 cap.** The proposal lists it among the static constraints. ethrex keeps
   enforcing it where it did, in the VM and on admission, now with the claims' costs inside
   `frame_tx_intrinsic_gas`.
6. **JSON form of a claim.** The proposal defines none. ethrex serializes a claim as
   `{"verifier", "key", "msg", "gasLimit", "witnessLen"}`, and a transaction's `claims` before
   its `frames`.

### Verification

7. **Where claims are verified.** The proposal requires every claim to hold before any frame
   executes. ethrex verifies a block's claims in one step before the block executes, and a
   pending transaction's on admission. The VM does not verify claims itself: `HASCLAIM` reads
   `tx.claims`. Any other caller that executes a frame transaction (a simulation, a test that
   drives the VM directly) therefore treats its claims as satisfied.
8. **A claim with a malformed `key` or `msg` in a block.** Such a transaction is invalid by the
   static constraints, so its block is invalid. ethrex reports it from the claim check
   (`MalformedClaim`), since that claim has no dependency to verify.
9. **The verifier's entry charge.** The proposal says the verifier's "warm or cold" access is
   drawn from `claim.gas_limit`. The pure context starts with only the precompiles warm, so a
   precompile verifier pays the warm cost (100) and a contract verifier always pays the cold one
   (2,600). A claim whose `gas_limit` does not cover it is not satisfied.
10. **Instructions of later EIPs in the pure context.** The proposal halts on any instruction a
    later EIP introduces unless that EIP permits it. ethrex builds the pure table from Hegotá's
    and halts on the three it has from other EIPs (`TXTRACE`, `EVENTDATACOPY`, `SETCODEFROM`),
    none of which says anything about the pure context.
11. **The pure call's context.** The proposal makes `ADDRESS`, `CALLER` and `ORIGIN` unreadable
    and so does not say what they are. ethrex calls the verifier from `ENTRY_POINT`, at the
    verifier's own address, under a placeholder transaction.
12. **Block access list.** The proposal says a protocol verifier adds nothing to the EIP-7928
    block access list. ethrex records nothing for a custom verifier either: its claim is
    verified outside every transaction, against the pre-state, and it can read no state but its
    own code.
13. **Signature encodings.** As the proposal's functions: one accepted encoding per ECDSA
    signature. ethrex checks the ranges before it calls the curve library, so a high `s` is
    rejected for P-256 although `P256VERIFY` accepts it.

### Block

14. **Position of the new fields.** The proposal does not place them. `claim_witnesses_hash` is
    the header field after `slot_number`, and `claim_witnesses` is the body's fourth item, after
    the withdrawals. Both are where the branch this one started from had the fields they replace.
15. **A block without dependencies.** The proposal says its `claim_witnesses` is the empty byte
    string. ethrex takes that as the only valid form: `0x00 || rlp([])`, an unknown version byte,
    bytes after the list and a list item that is not a byte string are all invalid.
16. **The header commitment is checked with the witnesses.** Rule 2 is checked by
    `verify_claim_witnesses`, not only by the body validation, because one of ethrex's two
    import paths does not run the body validation.
17. **Order of the checks and their errors.** The proposal lists three rules. ethrex checks, in
    order: the length and the form (`InvalidClaimWitnesses`), the commitment
    (`ClaimWitnessesHashMismatch`), the claims' form (`MalformedClaim`), the number of witnesses
    (`ClaimWitnessesCountMismatch`), the claims' gas (entry 18), then each witness in order
    (`ClaimNotSatisfied(index)`). The witnesses are verified in sequence, not in parallel.
18. **The work of the claim check.** The proposal verifies every dependency before any
    transaction executes, while the rules that bound a block's gas apply as its transactions
    execute. Before it runs a verifier, ethrex adds up the gas of the claims of the block's
    frame transactions and rejects the block when the total is over its gas limit
    (`ClaimGasExceedsGasLimit`, reported as a gas allowance error). A valid block never fails
    this, since a claim's gas is part of its transaction's intrinsic gas. Without it, a block
    that execution would reject could make a node run a verifier for up to 2**64 gas.
19. **Engine API.** The proposal passes `claim_witnesses` as an opaque byte string through
    `engine_newPayload` and `engine_getPayload`, and names no method version or JSON key. ethrex
    adds `claimWitnesses`, a hex string, to the payload of the methods Hegotá already uses
    (`engine_newPayloadV5`, `engine_getPayloadV6`) and to the payload bodies. Absent means empty
    from Hegotá on. Before Hegotá a non-empty value makes the block invalid.
20. **Block JSON.** Not in the proposal. `eth_getBlockBy*` returns `claimWitnessesHash` always
    and `claimWitnesses` when it returns full transactions.
21. **Genesis.** A genesis at Hegotá commits to `keccak256("")` and has empty claim witnesses.
22. **Version byte.** One function, `decode_claim_witnesses`, decides what the byte string means
    for each version byte and accepts only `0x00`.

### Mempool and block building

23. **The pooled representation is the only way in.** `PooledTransactions` and
    `eth_sendRawTransaction` take a frame transaction only in its pooled representation, also
    when it has no claims (with `witnesses` empty). A bare `tx_body` sent to
    `eth_sendRawTransaction` is rejected with a message that says so.
24. **Blob sidecar.** The proposal has one `wrapper_version` for the whole wrapper. With version
    0 the sidecar is always `[blobs, commitments, cell_proofs]`, the EIP-7594 form; a blob
    sidecar with per-blob proofs has no encoding.
25. **A second copy with other witnesses.** A witness is not covered by the transaction hash, so
    two valid pooled forms of one transaction can differ. ethrex keeps the first and ignores the
    rest.
26. **A transaction that cannot fit any block.** The proposal bounds one witness at 1 MiB and
    a block's witnesses at 2 MiB. ethrex rejects, on admission and before it verifies anything,
    a transaction whose own witnesses exceed `MAX_BLOCK_WITNESS_BYTES`, since no block could
    carry it. Claims that resolve to one dependency count as one witness. The EIP-7825 cap
    rejects such a transaction too, but only once its gas is computed.
27. **Size of a pooled transaction.** The proposal bounds the witnesses through the claims and
    gives no limit for the transaction body or for the pooled representation as a whole. ethrex
    caps the representation as received, before any witness is verified, at the sum of:
    - the transaction, with its blob sidecar when it has one: `MAX_TX_SIZE` (128 KiB), or
      `MAX_BLOB_TX_SIZE` (1 MiB) with blobs. This term is node policy, the caps ethrex holds
      every transaction type to;
    - its witnesses: one for each claim, each of the length its claim resolves to, counting at
      most `MAX_CLAIMS` claims and at most `MAX_CLAIM_WITNESS_BYTES` per witness. This term
      comes from the proposal;
    - 16 bytes for the wrapper version and the list headers.

    The cap is checked at the pool's entry, when `eth_sendRawTransaction` decodes a submission
    and in the handlers of `PooledTransactions`. The decoder itself rejects a `witnesses` list
    longer than the claims allow from the length in its header, before it reads the list. The
    transaction is still held to its own cap, and each witness to its exact length, by the
    checks that follow. There is no limit on the witness bytes the pool holds in total.
28. **`claim_verification_cost` against `MAX_VERIFY_GAS`.** As the proposal: it is added to the
    validation prefix's execution limits. ethrex also rejects, earlier and with its own error, a
    transaction whose claims alone exceed the limit.
29. **Revalidation.** The proposal re-simulates the affected prefixes after each block. ethrex
    does not verify witnesses again there: a protocol verifier's result depends on no state, and
    custom claims are verified again when the transaction is built into a block.
30. **Building.** The proposal says nothing about it. The builder verifies a transaction's
    custom claims against the pre-state of the block it builds and drops the transaction from
    the pool when one fails. It skips, and keeps in the pool, a transaction whose witnesses do
    not fit the block. When two transactions share a dependency it keeps the first one's witness.
31. **No limit flag.** `MAX_CLAIMS` is a consensus constant, so the option that bounded the
    signatures of a transaction in the pool is removed.
32. **Peers.** A peer that sends a transaction with an invalid witness is not penalized, as for
    any other transaction the pool rejects. The proposal does not ask for it. A response whose
    pooled representation has more witness bytes than its claims allow does not decode, and is
    treated as any message that does not decode.

### Networking and RPC

33. **No new protocol version.** As the proposal. The `eth/73` version and its two messages,
    which the branch this one started from added, are removed.
34. **eth/72.** The proposal does not consider it. There a blob transaction travels without its
    blobs, which are sampled by cell. That encoding and its cell mask are defined for type 3
    only, so a frame transaction with blobs travels whole.
35. **A frame transaction in a `Transactions` message.** ethrex does not send one. One received
    is admitted only if it has no claims, since it brings no witnesses.

### EVM

36. **`TXPARAM`.** The proposal's table, plus the four parameters of EIP-8250 (`0x0D` to
    `0x10`), with `0x01` returning `nonce_seq`.
37. **Default code.** As the proposal, plus one check ethrex already had: a frame that allows
    the execution scope reverts unless its target is the sender. The static constraints already
    exclude that case.

### Other

38. **Stateless execution.** The proposal does not cover it. The guest verifies a block's
    claims with the same function as the node, and refuses a block with a `LEANSPHINCS_VERIFIER`
    claim when the verifier is not linked into its build.
39. **Metrics.** Renamed to the `eip8141_claims_` prefix; those of the removed gossip are gone.
40. **Test-suite exception names.** The consensus test runner maps
    `BlockException.INVALID_CLAIM_WITNESSES` and `BlockException.INVALID_CLAIM_WITNESSES_HASH`.
    No test suite defines names for this proposal yet, so these two are placeholders.
41. **Reference vectors.** There is no other implementation to take vectors from. The golden
    vector of the encoding and the two hashes comes from a second implementation written for
    the purpose with its own RLP and Keccak-256.
42. **Devnet network file.** `fixtures/networks/pq-el-devnet-0.yaml` is removed: it described a
    network for the design this branch started from.

## Where the proposal is ambiguous or incomplete

- **Custom verifiers and the block access list.** The text excludes protocol verifiers from
  the block access list and says nothing about a custom verifier, whose code a node does read
  from the pre-state. Decision 12 records nothing. A stateless verifier still needs that code
  in its execution witness.
- **A verifier whose code changes.** A custom claim is verified against the block's pre-state
  and its transaction executes later in the block. The text does not say whether anything binds
  the two. Nothing does here: a claim that held in the pre-state stays satisfied for the block.
- **`MAX_CLAIM_WITNESS_BYTES` cannot bind.** The calldata floor charges a custom witness 64 gas
  per byte and the EIP-7825 cap of 16,777,216 gas applies to the floor, so the custom witnesses
  of one transaction total under 262,144 bytes. The 1 MiB constant is never the limit that
  binds, and no valid transaction comes near `MAX_BLOCK_WITNESS_BYTES` on its own. The
  encoding still lets a transaction declare 64 MiB of witnesses, which a node has to reject
  before it does any work on them; see decision 26.
- **Size of the pooled representation.** The claims fix how many witnesses a pooled
  representation has and how long each is. Nothing bounds the transaction body or the
  representation as a whole, so what a node accepts is its own policy. See decision 27.
- **`claim_witnesses` and the block size limit.** The text bounds `claim_witnesses` at 2 MiB
  and does not say whether it counts toward EIP-7934's limit on a block's RLP size. Here it
  does: it is part of the body, so the builder counts it and a block over the limit is invalid.
- **"Warm or cold" entry access.** With only the precompiles warm, a contract verifier is never
  warm. See decision 9.
- **`wrapper_version` and blobs.** The pooled wrapper has one version for the witnesses and the
  blob sidecar, and the text points to EIP-7594 for both the version and the sidecar. See
  decision 24.
- **Protocol versions that elide blobs.** The pooled representation carries the whole sidecar.
  The text does not say how it combines with a protocol version in which blob payloads are
  fetched by cell. See decision 34.
- **The work an invalid block can cause.** Rule 3 runs before any transaction executes, and
  the text does not say which gas rules hold by then. Until a transaction's gas is checked
  against the EIP-7825 cap and the block's gas limit, a claim's `gas_limit` is bounded only by
  2**64, so a node that follows the text's order runs a verifier for as long as a block's
  author chooses. See decision 18.
- **`TXPARAM` and the nonce.** The table has `nonce`; with EIP-8250 the transaction has none.
  See decision 36.
- **Constants marked provisional.** `MAX_BLOCK_WITNESS_BYTES` and `WITNESS_BYTE_GAS` are
  provisional in the text, and are implemented with the values it gives.

## Not implemented

- **Aggregation.** `claim_witnesses` has the raw form only. There is no proof of the witnesses,
  no version byte other than `0x00`, and nothing that depends on a later fork.
- **The consensus client.** Nothing outside the execution client changes. A consensus client
  has to carry `claim_witnesses` in the execution payload, bounded by
  `MAX_BLOCK_WITNESS_BYTES`, and pass it through the Engine API.
- **The SSZ payload of stateless validation.** `NewPayloadRequest` has no `claim_witnesses`
  field, so the path that validates a block from that request cannot carry a Hegotá block. The
  guest's block execution, which takes whole blocks, does verify claims.
- **Pruning `claim_witnesses` from history.** The proposal allows it. ethrex stores them with
  the body and serves them with it.
- **Direct evaluation of protocol-defined frames.** The proposal allows a node to skip the
  simulation of a validation prefix made only of protocol-defined frames. ethrex always
  simulates.
- **Building a block from transactions given explicitly.** A builder call that names its
  transactions (`testing_buildBlockV1`) takes bare transactions, so it can include a
  transaction with claims only if the pool already has its witnesses.
- **Pool rules the base did not have.** Payer reservations, the per-payer exposure bound, the
  eviction order and replacement increments are as they were on the base. This branch changes
  only what claims and witnesses require.
- **Parallel claim verification.** A block's dependencies are verified one after another.
- **A limit on the witness bytes the pool holds in total.** There is none, as there was none
  on the branch this one started from. Each transaction's witnesses are bounded (decisions 26
  and 27), and the pool's limits on the number of transactions apply.
