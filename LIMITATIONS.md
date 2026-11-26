# Known limitations, assumptions and asymmetries

## Scope

- **One execution client, one machine.** Everything is ethrex on one desktop-class machine. Times
  are that machine's. A second machine with the same CPU and slower memory proves about 23% slower
  (`RESULTS.md`, "The second host"), which points to memory bandwidth as the prover's bound; that
  cause is inferred, not measured.
- **Provisional values.** Every alternative runs with its own proposal's provisional constants.
  Capacity, gas and the limit that binds are consequences of those values. No value was tuned and
  no schedule was normalized across alternatives: that is a different experiment.
- **Workloads.** Blocks hold one kind of transaction at a time, from accounts that each send one
  transaction and pay for themselves. Mixed blocks, sponsored transactions and state of realistic
  size are not measured.
- **No mempool aggregation, no leanPCS.** Milestone 2 aggregates in the block builder only. The
  roadmap items are analysed at specification level (`analysis/`), not implemented.

## The harness

- It runs in-process: no network round trip (the announce and request exchange between peers is
  skipped; the peer form is decoded and admitted through the networking layer's entry point), no
  consensus client, no Engine API in the timed path.
- Block construction has no deadline. At milestone 2 the proof is made inside it, so construction
  times at capacity (7.6 to 9.3 s on Alternatives 1, 3 and 4) are the time to prove a full block,
  not a time budget. None of the four implementations bounds the proving work, sets a deadline or
  falls back to a block without those transactions if proving fails or overruns: a liveness risk
  for a real builder. The missing mechanism is the same on the four because they share the
  backend; the exposure is not: about 1 s for Alternative 2's fullest block against 7.6 to 9.3 s.
  It also bounds the capacity figures of milestone 2: with a proving budget of one or two
  seconds about 400 or 800 signatures fit, in the four alike (estimated from the prover's rate).
- Every account reads its declaration at a fixed position, so the validation frame carries no
  data on any alternative. The branches' own example accounts pass 64 bytes (Alternative 1) and
  32 bytes (Alternative 3) there; with them those transactions would be 281 and 175 bytes, not
  216 and 144.
- Some informative fields of a record are imprecise and are not used in the tables:
  `capacity.block_bytes_left` counts the aggregate proof although three branches leave it out of
  the block size check; `gas.first_transaction_gas_limit` uses the fork-less gas function (the
  tables take the adapter's fork-aware value); `capacity.stopped_by` cannot name a proposal's own
  limit (the tables take it from the record's list of limits); the meta file's `settings.fork`
  echoes an environment variable and says `hegota` for IStar runs (each record's `fork` field is
  right).
- The one-thread pass sets one execution thread. It does not make the prover single-threaded (the
  standalone benchmark has the prover's thread sweep), and the pipeline keeps its state-root pool
  of 17 threads, so the sequential path is the measurement on one thread alone.
- Admission statistics are over every transaction offered in the 30 iterations; the other
  timings are over the 30 iterations. The columns "The gas limit alone admits" and "Peer form of
  those transactions" are computed, not measured (the gas limit over one transaction's gas; one
  transaction's peer form times the transactions included).
- The baseline is built with Rust 1.93.0 and the alternatives with 1.97.1; the EIP-1559 reference
  workloads run on every branch for a same-compiler reference.

## Asymmetries between the implementations (not between the proposals)

- **Where signatures are verified at import.** Alternative 2 verifies a proof frame's signature
  inside transaction execution, which the pipeline path runs on all threads. Alternatives 1, 3 and
  4 verify a block's signatures in one loop on one thread before execution. So at milestone 1 the
  pipeline import is about five times faster on Alternative 2 (9.5 ms against about 46 ms at
  capacity). Nothing in Alternatives 1, 3 or 4 prevents verifying in parallel; it was not
  implemented, and the branches were measured as they are. The one-thread column and the
  micro-benchmark (256 verifications: 26 ms on one thread, 1.3 ms on 32) bound what it would give.
- **An overhead of the Alternative 1 and 3 implementations.** On one thread at capacity their
  import is still 6 to 7 ms slower than Alternative 2's (about 54 against 48 ms), beyond the cost
  of the signatures. It was not investigated.
- **Block construction at milestone 1.** Alternative 2's builder verifies every signature again
  while executing; the others reuse what the pool verified (48.5 ms against 16 to 21 ms).
- **Admission.** The four verify each signature once at admission, on one thread.
- **Starting trees.** The branches of Alternatives 3 and 4 were written starting from the tree of
  Alternative 1, and Alternative 2's from the baseline. Line counts are net differences from the
  common base, so what a branch inherited and kept is counted for it. Alternatives 1 and 3 share
  one implementation: their numbers are not two independent measurements.

## Assumptions taken where a text is silent (all in `m2/DESIGN.md`)

- **The fork of milestone 2.** IStar, the fork after Hegotá. The client had no such fork; each
  branch adds it in a commit of its own (22 to 24 production lines), reported apart from the
  proposal.
- **Alternative 1 at milestone 2** takes EIP-8288's block (the proof, two header fields, the
  Engine API field) and EIP-8288's charge of 30,000 gas per declaration in place of its own
  witness charge. EIP-8504's text names EIP-8288 as the upgrade path but does not state what
  replaces its charge; the capacity gain of Alternative 1 at milestone 2 rests on this reading.
  EIP-8288 leaves `DEPS_HASH` and `AGGREGATED_VK` undefined: `block_deps_hash` is taken as
  Keccak-256 over the dependencies and is checked beside the proof, because the backend verifies
  against the claim list, not against a digest. EIP-8288 does not say how a syncing node obtains
  the proof: it rides with the block body.
- **Alternative 3** is a design note, not a specification. Its milestone 1 borrows EIP-8504's
  witness list, header commitment, Engine API field, mempool wrapper and witness charge, since the
  note assumes aggregation from the start; its milestone 2 is EIP-8288's block as for Alternative
  1. Its `PCS` scheme and ML-DSA flow are not implemented.
- **Alternative 2 at milestone 2.** The text says a later upgrade may strip a proof and that "the
  stripped frame keeps its elided form", without an encoding. Chosen: the frame's data becomes the
  list `[claim, proof_length]`; the transaction hash stays the hash of what the block carries, so
  it differs from the pool's; a committed proof is never stripped (the backend proves
  `(key, message)` claims and cannot show that a signature hashes to a digest); gas is unchanged,
  as the text says. Block field, header field, Engine API field and consensus field are all new at
  this milestone and chosen here.
- **Alternative 4 at milestone 2.** The text names a new version byte for `claim_witnesses` and
  what it carries, not the encoding. Chosen: `0x01 || rlp([aggregate_proof, [raw witnesses of the
  rest]])`, version `0x00` not valid from IStar, gas unchanged (the text mentions a later discount
  without defining it), and the builder reserves 1 MiB for the proof toward the 2 MiB cap.
- **Gas at milestone 2 therefore differs by text**: 56,444 and 55,664 per transfer on
  Alternatives 1 and 3, unchanged at 519,009 on Alternative 2 and 66,876 on Alternative 4. The
  number of transactions per block follows from it.

## Differences between the branches on cases that are not exercised

- A chain that schedules LStar (a later fork of the client, with EIP-8079) without IStar takes
  IStar's rules from LStar on Alternatives 1, 3 and 4, and has no aggregated block on Alternative 2.
- The order of the trailing header fields of an LStar block is not the same on the four branches.
- Alternative 2 lets an IStar block keep its proofs inside the transactions (only the builder
  strips all of them); on the other three an IStar block with leanSPHINCS claims must carry the
  proof.
- Engine API reading of an absent proof field differs between Alternative 1 (read as empty) and
  Alternative 2 (invalid).

## Other

- The specification-level statements (transition matrix, extensibility) count sentences in
  Motivation and Rationale sections as "specified"; no text specifies milestone 2 normatively.
- Consensus-client changes were implemented in one client that tells payload containers apart by
  their bytes; the commit that adds decoding by fork epoch (657 lines added) is that client's
  missing fork machinery and is charged to no alternative. In that client, though, only the
  milestone-2 change of Alternatives 1 and 3 required it (Alternative 2's appended field is told
  apart by its bytes, a shortcut a client with fork machinery would not use).
- Existing Hegotá fixtures cannot run on the branches that change the header (Alternatives 1, 3,
  4): see `COMPATIBILITY.md`, section 5. On Alternative 2, 34 cases in 6 fixture files differ in
  gas used; the code explains both directions (the three verifier precompile addresses are warm,
  and a failed call to one consumes the gas forwarded to it), but the cases were not traced one
  by one.
- The gas cap of EIP-7825 is checked at execution and not at pool admission on every tree, the
  baseline included.
- `report/REPORT.md`, section G, has the full lists: implementation asymmetries and their effect,
  what follows from a proposal against what is a decision of an implementation, and the points
  that were not verified. `report/VERIFICATION.md` is the independent check of the report's numbers.
- Lines of code depend on the classification rules of `scripts/complexity.py` and on how each
  implementer split responsibilities between files; the per-file counts are in `data/complexity/`.
- The notes in `notes/` are the implementers' reports as written; some predate the
  move of the aggregated block from LStar to IStar and say LStar.
