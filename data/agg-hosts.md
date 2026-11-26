# Standalone aggregation campaign: the two hosts

Same campaign (`scripts/agg-campaign.sh`, 26 configurations), same binary source, same CPU model.

| | measurement-host (host of every timing table) | second-host (replica) |
|---|---|---|
| CPU | AMD Ryzen 9 9950X3D, 16 cores / 32 threads | same |
| Memory | 2 x 32 GB DDR5, running at 4800 MT/s | 4 x 32 GB DDR5, running at 3600 MT/s |
| OS | Debian 13, Linux x86_64 | same |
| Frequency scaling | amd-pstate active, governor powersave, EPP performance | same |
| Toolchain | Rust 1.97.1 | Rust 1.97.1 (pinned by the crate) |

What agrees and what does not:

- Proof sizes are identical on both hosts for every configuration: the proofs are deterministic.
- Single-threaded quantities agree within 3.6%: verifying a proof, verifying the signatures
  one by one, and proving with one thread.
- Multi-threaded proving is about 23% slower on office-2 at every batch size from 128 signatures
  up (for example 4,096 signatures: 10.6 s against 13.1 s), and the gap grows with the thread
  count (2 threads: 7%, 4: 13%, 8: 16%, 16: 22%).

Reading (inferred, not measured): the prover is bound by memory bandwidth, not by cores (16 threads give 3.8 times the
speed of one), so two machines with the same CPU differ by a quarter because of their memory
configuration. Proving times in the report are office-4's, and hold for that machine.
