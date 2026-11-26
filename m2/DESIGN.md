# Milestone 2: builder-side aggregation, per alternative

What every milestone-2 variant shares, and what each alternative changes. Where a proposal's text
does not determine a point, the choice made here is marked **assumption** and is repeated in the
report.

## Shared by the four alternatives

- **Values.** Every alternative runs with its own provisional constants (gas, limits), at both
  milestones. Nothing is normalized across alternatives: tuning those values is a different
  experiment.

- **Scope.** Users sign and submit as in milestone 1. The mempool, its wrapper and its
  peer-to-peer messages do not change: a pooled transaction still travels with its raw signature.
  Only the block changes: the builder replaces the block's leanSPHINCS signatures with one proof.
- **Backend.** leanVM's recursive aggregation (`lean_vm` at revision
  `92a97c919b2f2d6fe09853090b6b23f781ecec07`, the revision the leanSPHINCS verifier of milestone 1
  comes from), experimental prover. One module, byte-identical on every branch:
  `m2/leansphincs_aggregation.rs` here, `crates/common/crypto/leansphincs_aggregation.rs` in ethrex,
  behind the `leansphincs-aggregation` feature of `ethrex-crypto`.
  - `leansphincs_aggregate(&[((public_key, message), signature)]) -> Result<Vec<u8>, _>`
  - `leansphincs_aggregate_verify(&[(public_key, message)], proof) -> bool`
  - A tree: leaves of at most 512 signatures, nodes of at most 16 children, rate 1/2, built
    sequentially under a process-wide lock (the prover allows one proof at a time in a process).
- **Statement.** The proof covers exactly the block's leanSPHINCS claims, as `(public key, message)`
  pairs with the message resolved (a zero or empty message stands for the transaction's signature
  hash). A validator rebuilds the claims from the block and verifies the proof against them, so a
  missing, substituted or extra claim makes the block invalid.
- **Activation.** `Fork::IStar` (`istarTime`), the fork that follows Hegotá. ethrex's fork list
  goes from Hegota to LStar, a later fork with content of its own (EIP-8079: the `burned_fees`
  header field and the EXECUTE precompile), so the milestone-2 branches add IStar between the two,
  in a commit of its own that changes no behaviour, and gate the aggregated block on it. LStar and
  EIP-8079 stay as they are on the baseline. (The first implementation gated on LStar and
  was corrected on 2026-11-26. Wherever the rest of this document or the
  reports of the first implementation say LStar for the aggregated block, read IStar.)
- **Empty case.** A block without leanSPHINCS claims carries an empty proof.
- **Size bound.** A proof longer than 1 MiB (`MAX_DEPENDENCY_PROOF_BYTES` of EIP-8288) is invalid
  on every branch.
- **Builder.** The proof is made once, when the payload is finalized, from the witnesses of the
  transactions the block includes. A transaction whose signature is invalid never reaches the
  builder (the pool verified it), so proving does not fail on honest input.
- **Stateless guest.** Unchanged from milestone 1: it rejects blocks with leanSPHINCS claims.

## Alternative 1 (EIP-8504) -> EIP-8288's block

Transactions, accounts, the mempool wrapper and `eth/73` are unchanged. From LStar:

- The block body's `dependency_witnesses` list is gone. The block carries `dependency_proof`
  (bytes). It is not part of the body's RLP commitment roots; the header commits to it.
- Header: `dependency_witnesses_hash` is replaced by `dependency_proof_hash =
  keccak256(dependency_proof)` and `block_deps_hash = get_deps_hash(dependencies(block))`.
  `DEPS_HASH` is Keccak-256 over the concatenation of `data_hash || verification_key_hash` of the
  block's dependencies in their order. **Assumption** (`DEPS_HASH` is "TBD" in EIP-8288).
- Engine API: `dependencyWitnesses` is replaced by `dependencyProof` (hex bytes).
- Validity (EIP-8288, "Block validity"): `block_deps_hash` matches, the proof is within the size
  bound, `dependency_proof_hash` matches, and the proof is empty when there are no dependencies or
  else verifies against the block's dependencies.
- Gas: `LEANSPHINCS_WITNESS_GAS` per dependency is replaced by EIP-8288's
  `dependency_proof_gas(tx) = LEANSTARK_VERIFICATION_GAS (30000) * len(dependency_triples(tx))`,
  duplicates included, in the intrinsic gas. The frame's `limits.execution` rule does not change.
- Storage and devp2p: the proof is stored with the block and travels in `BlockBodies` after the
  body's other items. **Assumption** (EIP-8288 does not say how a syncing node gets it).

## Alternative 3 (signature list) -> the same block as Alternative 1

The note keeps EIP-8288's wrapper, recursion and proof. Everything in the Alternative 1 section
applies, with `dependencies(tx)` derived from the `LEANSPHINCS` entries of the signature list, and
`dependency_proof_gas` counted per `LEANSPHINCS` entry.

## Alternative 4 (declarative claims) -> `claim_witnesses` version `0x01`

The path the proposal names. Transactions, `tx_hash`, `HASCLAIM`, accounts, the pooled form, the
header field (`claim_witnesses_hash = keccak256(claim_witnesses)`), the Engine API field and the
consensus-layer field are unchanged. From LStar:

- `claim_witnesses` is `b""` when the block has no dependencies, else
  `0x01 || rlp([aggregate_proof, [witness, ...]])`: `aggregate_proof` covers the dependencies whose
  verifier is `LEANSPHINCS_VERIFIER` (empty bytes when there is none), and the list holds the raw
  witnesses of the remaining dependencies, in `block_dependencies` order. **Assumption** (the text
  names the version byte and what it carries, not the encoding).
- Version `0x00` is not accepted from LStar on. **Assumption.**
- Gas: unchanged. The text derives every charge from `tx_body` and names a later discount without
  defining it, so a leanSPHINCS claim still pays `13200 + 4 * 7740`.
- `MAX_BLOCK_WITNESS_BYTES` still bounds `claim_witnesses`.

## Alternative 2 (proof frames) -> stripped proofs

The path the proposal's Aggregation rationale describes: "a later EIP can let the protocol strip a
proof if `PROOF_READ_FLAG` is clear, the block's aggregate proof covers the claim, and the frame's
limit covers its verifier's cost. The stripped frame keeps its elided form." Milestone 1 of this
alternative has no block, Engine API or consensus-layer change, so those arrive here. From LStar:

- **Stripped frame.** In a block, the `data` of a proof frame may be the RLP list
  `[claim, proof_length]` (the elided form of the signature hash) in place of the byte string
  `key || msg || proof`. A frame may be stripped only if its verifier is `LEANSPHINCS_VERIFIER`,
  `PROOF_READ_FLAG` and `PROOF_COMMIT_FLAG` are clear, and `proof_length` is 7740. A committed
  proof is never stripped: the backend proves `(public key, message)` claims and cannot show that
  a signature hashes to a digest. **Assumption** (the text leaves the encoding to the later EIP).
- A stripped transaction is valid only in a block. The pool and `eth_sendRawTransaction` reject it.
- **Transaction hash.** Unchanged rule: the hash of the encoding the block carries. A stripped
  transaction therefore has a different hash in the block than it had in the pool, and the node
  indexes it by the hash of what the block carries, as it does every transaction. Nothing maps the
  pool hash to it: a sender computes the stripped hash itself. **Assumption**, and a finding: the
  text says the signature hash and the charge do not change, and is silent on the transaction
  hash, which covers the proof.
- **Execution.** A stripped proof frame does not call its verifier. It is charged its whole
  execution limit and its claim holds, as for a verified one. `PROOFPARAM`, the proof count and
  the data length other frames observe (64 + `proof_length`) do not change.
- **Gas.** Unchanged, as the text says: the payer's charge is a function of the signature hash.
- **Block.** The builder strips every eligible proof frame and aggregates the stripped claims.
  The block carries `aggregate_proof` (bytes) beside the body, the header commits to it with
  `aggregate_proof_hash = keccak256(aggregate_proof)`, and the Engine API payload carries
  `aggregateProof`. Validity: the proof is within the size bound, the hash matches, and the proof
  is empty when the block has no stripped frame or else verifies against the claims of the
  block's stripped frames (sorted, deduplicated). A block may mix stripped and unstripped frames.
- Storage and devp2p: as in Alternative 1.

## Notes from the first implementation (Alternative 1), for the other branches

- `tooling/Cargo.lock` is a second lock file. `cd tooling && cargo check ...` adds the `lean_vm`
  crates to it (about 200 lines); commit it as its own small commit. `apply-aggregation-module.py`
  does not touch it.
- A milestone-1 unit test schedules only `lstar_time` and expects an LStar block whose witness list
  is present but too short to be rejected (`a_later_fork_scheduled_without_hegota_still_requires_witnesses`
  in `crates/blockchain/dependency_witnesses.rs`). LStar is the fork that changes, so on Alternative
  1 the witness check returns early from LStar only when the block carries no list; a list an LStar
  block still carries is checked as before and the block is then rejected by the proof check. The
  milestone-1 test stays unchanged and a mirror test covers the proof. Alternative 3 inherits the
  same test; Alternative 4 has its own equivalent, to be handled the same way.
- Alternative 1 as implemented (`pqx-a1-m2`): the proof is the last optional item of the block
  body, after the witness list, so storage and `BlockBodies` carry it with no new message; it is
  left out of EIP-7934's size check and of the builder's size accounting (EIP-8288 keeps it out of
  the body); `dependency_proof_hash` and `block_deps_hash` follow `burned_fees` in the header; a
  chain that starts in LStar has neither in its genesis block; the proof is made once, at the end
  of the payload build loop, on a blocking thread; the proof gas is in the mandatory costs, so on
  both sides of `max_gas`; gas functions gained fork-taking `_at(fork)` variants. The other
  branches follow the same choices where they apply. Reports in this repository always count the
  proof's bytes in a block's size, whatever the client's own size field says.
