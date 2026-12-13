# Post-quantum execution proposals for Hegotá: an experimental comparison

Four proposals that give Ethereum's execution layer native post-quantum (leanSPHINCS) signatures on
top of EIP-8141 frame transactions were implemented on the ethrex execution client, each from the
same baseline commit and at two milestones, and measured with one harness. This repository is the
evidence of that experiment: the report, the record of its independent verification, the raw
measurements, the tables built from them, the harness, the scripts and the specifications at the
revisions that were used.

## Documents

| Document | What it holds |
|---|---|
| [`report/REPORT.md`](report/REPORT.md) | The technical report, sections A to H: specification comparison, milestone 1, milestone 2, implementation complexity, transition, extensibility, findings and limitations, reproducibility |
| [`report/VERIFICATION.md`](report/VERIFICATION.md) | The independent check of the report against the raw records, and what was corrected |
| [`RESULTS.md`](RESULTS.md) | The comparative tables, built from the raw data |
| [`METHODOLOGY.md`](METHODOLOGY.md) | Machines, build, what the harness does, workloads, statistics, how each quantity is obtained |
| [`COMPATIBILITY.md`](COMPATIBILITY.md) | Correctness and compatibility tests: suites, the common checks, account migration, the transition, regression runs, the consensus client |
| [`LIMITATIONS.md`](LIMITATIONS.md) | Known limitations, assumptions taken where a text is silent, asymmetries between the implementations |
| [`COMMITS.md`](COMMITS.md) | Every commit and tree that was measured, counted or tested, with permanent links |
| [`specs/README.md`](specs/README.md) | The specifications at their pinned revisions, with hashes and terms of redistribution |

## What was compared

| Label | Proposal |
|---|---|
| Alternative 1 | EIP-8504, proof frames for leanSPHINCS signatures |
| Alternative 2 | A rewrite of EIP-8141 with a PROOF frame mode and verifier precompiles |
| Alternative 3 | The design note "Signature list, not proof frames" |
| Alternative 4 | A rewrite of EIP-8141 with declarative claims and segregated witnesses |

| Milestone | What it is | Fork |
|---|---|---|
| 1 | Native leanSPHINCS: every signature is carried and verified on its own | Hegotá |
| 2 | Aggregation by the block builder: one aggregate proof replaces the signatures of a block; the mempool is unchanged | IStar, the fork after Hegotá |

Each alternative runs under its own proposal's provisional constants (gas, limits). Nothing is
normalized or tuned across the alternatives, and every result holds for those values only.
Alternative 1 is the proposal of the authors of the report; the report's disclosure and section G
say how the results are set against that.

## Implementations, measured trees and data

One row per measured tree. The label is the one the data files use. The tree is the git tree that
was copied to the measurement host, and the commit is the commit of the branch that has that tree;
the link names the commit and does not move.

| Label | What | Specification | ethrex branch | ethrex commit | Git tree measured (the tree of that commit) | Consensus client (ethlambda) | Raw records |
|---|---|---|---|---|---|---|---|
| `base-m0` | Baseline: EIP-8141 frame transaction, secp256k1 | [EIP-8141 at `ade9e9ca`](https://github.com/ethereum/EIPs/blob/ade9e9cab7e148bba4cd293f916a4a189cd7a8aa/EIPS/eip-8141.md) | `pqx-base` | [`6cf389db73a5`](https://github.com/lambdaclass/ethrex/commit/6cf389db73a59770978188ebc9cd37ad31d01953) | `b587397f57d7964202b3959737338dc5e9f9dbc5` | none | [`base-m0.results.jsonl`](data/life-office-4/base-m0.results.jsonl) |
| `a1-m1` | Alternative 1, milestone 1 | [EIP-8504 at `96da3c17`](https://github.com/ethereum/EIPs/blob/96da3c17047ad31608c40bfe75049db78dc4417d/EIPS/eip-8504.md) | `eip-8504-proof-frames` | [`1b8a96a44bf8`](https://github.com/lambdaclass/ethrex/commit/1b8a96a44bf849b7e5a445e3924724ec527fe465) | `6b0f4b3e87d92936746b420d31e2c25bebca4077` | [`7aef8bd75316`](https://github.com/lambdaclass/ethlambda/commit/7aef8bd75316078010193684715359b26b5c2be6) | [`a1-m1.results.jsonl`](data/life-office-4/a1-m1.results.jsonl) |
| `a2-m1` | Alternative 2, milestone 1 | [EIP-8141 rewrite at `9c7074e0`](https://github.com/ethereum/EIPs/blob/9c7074e01b8698e057aa46363761a902f4e3edd8/EIPS/eip-8141.md) | `eip-8141-proof-frames` | [`af1dc758683f`](https://github.com/lambdaclass/ethrex/commit/af1dc758683ff2adab621dc75077361ef2978db7) | `d4f4ef78b0af831716176769f807434294cc4e94` | no change | [`a2-m1.results.jsonl`](data/life-office-4/a2-m1.results.jsonl) |
| `a3-m1` | Alternative 3, milestone 1 | design note, SHA-256 `b51cc9af…` ([`specs/README.md`](specs/README.md)) | `eip-8141-leansphincs-signature-list` | [`ba032e3075b6`](https://github.com/lambdaclass/ethrex/commit/ba032e3075b62201fe45e9c47b0fa8020ad333a0) | `a68e58fdb1c80ca795796ac3d25dda6a66d4fbfd` | [`7aef8bd75316`](https://github.com/lambdaclass/ethlambda/commit/7aef8bd75316078010193684715359b26b5c2be6) (as Alternative 1) | [`a3-m1.results.jsonl`](data/life-office-4/a3-m1.results.jsonl) |
| `a4-m1` | Alternative 4, milestone 1 | [EIP-8141 rewrite at `787a3761`](https://github.com/kevaundray/EIPs/blob/787a376141d35b76649be724df8ee629918651c7/EIPS/eip-8141.md) | `eip-8141-segregated-claims` | [`4e36b45f5a32`](https://github.com/lambdaclass/ethrex/commit/4e36b45f5a32cfddeec9a4251365df57f447c972) | `06079b5212213012e1d5ed128b0abdf140ffc414` | [`44ecfb324c19`](https://github.com/lambdaclass/ethlambda/commit/44ecfb324c198aac845a92131ab519d84358e2a1) | [`a4-m1.results.jsonl`](data/life-office-4/a4-m1.results.jsonl) |
| `a1-m2` | Alternative 1, milestone 2 | [EIP-8504 at `96da3c17`](https://github.com/ethereum/EIPs/blob/96da3c17047ad31608c40bfe75049db78dc4417d/EIPS/eip-8504.md) | `eip-8504-proof-frames` | [`4bf8a36b8d03`](https://github.com/lambdaclass/ethrex/commit/4bf8a36b8d0312aefe4771a943c8817a94067f64) | `48505021d477a623f6c8a5a3ae3390ecd4bf4b5e` | [`943112440ff0`](https://github.com/lambdaclass/ethlambda/commit/943112440ff0f342e8ebebb46187c90e85263140) | [`a1-m2.results.jsonl`](data/life-office-4/a1-m2.results.jsonl) |
| `a2-m2` | Alternative 2, milestone 2 | [EIP-8141 rewrite at `9c7074e0`](https://github.com/ethereum/EIPs/blob/9c7074e01b8698e057aa46363761a902f4e3edd8/EIPS/eip-8141.md) | `eip-8141-proof-frames` | [`a696cc0dca8c`](https://github.com/lambdaclass/ethrex/commit/a696cc0dca8c5d0378ccb1ef85ff4c62005f7ef5) | `bba3fd299182e53d9e122e5272f417a301182a64` | [`9d66ae104cc1`](https://github.com/lambdaclass/ethlambda/commit/9d66ae104cc118cb98ba638c38c536b63ec4472f) | [`a2-m2.results.jsonl`](data/life-office-4/a2-m2.results.jsonl) |
| `a3-m2` | Alternative 3, milestone 2 | design note, SHA-256 `b51cc9af…` ([`specs/README.md`](specs/README.md)) | `eip-8141-leansphincs-signature-list` | [`344010967539`](https://github.com/lambdaclass/ethrex/commit/34401096753994ab35360f34addf6686a38d8c7a) | `4634c666ec8843b4ff7415bd4bc904012df61a8a` | [`943112440ff0`](https://github.com/lambdaclass/ethlambda/commit/943112440ff0f342e8ebebb46187c90e85263140) (as Alternative 1) | [`a3-m2.results.jsonl`](data/life-office-4/a3-m2.results.jsonl) |
| `a4-m2` | Alternative 4, milestone 2 | [EIP-8141 rewrite at `787a3761`](https://github.com/kevaundray/EIPs/blob/787a376141d35b76649be724df8ee629918651c7/EIPS/eip-8141.md) | `eip-8141-segregated-claims` | [`95da93b97c8b`](https://github.com/lambdaclass/ethrex/commit/95da93b97c8bf41946aaee11a6bc7ef688490568) | `b556ca11e3d3817839e490da34dadc78d68a2bb8` | no further change | [`a4-m2.results.jsonl`](data/life-office-4/a4-m2.results.jsonl) |

- **Baseline of every branch:** [`c9d292a4997f`](https://github.com/lambdaclass/ethrex/commit/c9d292a4997faec4578598805f13ad04c1566c5d), the tip of `bogota-devnet-2`. `pqx-base` is that commit plus the harness.
- **One branch per alternative holds both milestones.** Milestone 1 is measured at the commit that adds the harness to the milestone-1 implementation, and milestone 2 at the branch tip: [`4bf8a36b8d03`](https://github.com/lambdaclass/ethrex/commit/4bf8a36b8d0312aefe4771a943c8817a94067f64), [`a696cc0dca8c`](https://github.com/lambdaclass/ethrex/commit/a696cc0dca8c5d0378ccb1ef85ff4c62005f7ef5), [`344010967539`](https://github.com/lambdaclass/ethrex/commit/34401096753994ab35360f34addf6686a38d8c7a) and [`95da93b97c8b`](https://github.com/lambdaclass/ethrex/commit/95da93b97c8bf41946aaee11a6bc7ef688490568).
- **Milestone-1 implementations without the harness** (what the line counts and the regression runs of milestone 1 use): [`897a4fc9ecd8`](https://github.com/lambdaclass/ethrex/commit/897a4fc9ecd869a8b86e99167fef46404ab1c50b), [`f9256461acad`](https://github.com/lambdaclass/ethrex/commit/f9256461acad49df759b354edb2a167585522667), [`24d7d20cf958`](https://github.com/lambdaclass/ethrex/commit/24d7d20cf958517d8dcf3e59a9f03d3fd05dd3d0), [`cec632319298`](https://github.com/lambdaclass/ethrex/commit/cec6323192984e0d2058ca7c54b52433054f6468) for Alternatives 1 to 4.
- **Alternative 4 at milestone 2** was copied to the host from a commit of a local working branch (`3b21a4d25762e025506c29f569bf133d5e868c66`, not published), which has the same tree as the commit of the row.
- **Alternative 3** has no consensus-client code of its own: it uses Alternative 1's.
- **Specifications, the aggregation library, every other commit** (the IStar fork commits, the consensus-client commits one by one, and the commits of local working branches that some runs recorded): [`specs/README.md`](specs/README.md) and [`COMMITS.md`](COMMITS.md).
- **Other data:** the micro-benchmark (`data/life-office-4/<label>.microbench.jsonl`), the standalone prover benchmark on two hosts (`data/agg-office-4/`, `data/agg-office-2/`, `data/agg-hosts.md`), the regression runs (`data/ef/`), the line counts (`data/complexity/`), the record of each copied tree (`data/runs/`).

## Reproducing

### The tables, from the recorded data

Nothing to build. Python 3 is enough.

```sh
scripts/life-analyze.py data/life-office-4          # data/life-office-4/summary.{md,csv,json}
scripts/agg-analyze.py data/agg-office-4            # the prover alone; data/agg-office-2 for the replica
scripts/report-tables.py data/life-office-4 data/complexity report/generated
scripts/ef-regression-compare.py data/ef base a1-m1 a2-m1 a3-m1 a4-m1 a1-m2 a2-m2 a3-m2 a4-m2 > data/ef/summary.md
```

The files these commands write are in the repository, so `git status` after running them says
whether the recorded data still gives the published tables.

### A measurement

On an idle Linux x86_64 machine with the Rust toolchain manager installed (each tree pins its own
compiler: 1.97.1 on the alternatives, 1.93.0 on the baseline). Milestone 2 needs about 5 GiB of
memory for the prover.

```sh
git clone https://github.com/lambdaclass/ethrex && cd ethrex
git checkout <ethrex commit>                         # from the table above

export RUSTFLAGS="-C target-cpu=native"
export PQX_OUT=<directory for the results>
export PQX_KEY_CACHE=<directory for the key and signature cache>
export PQX_GAS_LIMIT=200000000 PQX_ITERATIONS=30 PQX_ITERATIONS_LARGE=30 PQX_WARMUP=3

# Build first, then the twelve checks, then the three measured steps.
cargo test --release -p ethrex-test --test ethrex_tests --no-run
cargo test --release -p ethrex-test --test ethrex_tests -- --nocapture pqx::checks
cargo test --release -p ethrex-test --test ethrex_tests -- \
  --ignored --nocapture --test-threads=1 pqx::lifecycle::measure
RAYON_NUM_THREADS=1 PQX_N=256,max cargo test --release -p ethrex-test --test ethrex_tests -- \
  --ignored --nocapture --test-threads=1 pqx::lifecycle::measure
cargo test --release -p ethrex-test --test ethrex_tests -- \
  --ignored --nocapture --test-threads=1 pqx::lifecycle::verification_microbenchmark
```

- A tree of milestone 2 activates IStar at the genesis block by itself; no variable selects the fork.
- The harness is in each measured tree under `test/tests/pqx/`; [`harness/`](harness/) holds the same files, with one adapter per alternative and milestone, and [`harness/README.md`](harness/README.md) describes the record format and every variable.
- The campaigns that produced the data ran these steps behind a gate that discards a step when another process uses the machine: [`scripts/life-campaign.sh`](scripts/life-campaign.sh), [`scripts/quiet.sh`](scripts/quiet.sh), [`scripts/push-source.sh`](scripts/push-source.sh).

### The prover alone, the regression runs, the line counts

```sh
(cd aggbench && cargo build --release) && scripts/agg-campaign.sh       # writes data/agg/
scripts/ef-regression.sh <ethrex clone> <label>                         # one tree's regression run
scripts/complexity.py <ethrex clone> <base> <head> --label <name> --json <output file>
scripts/results-docs.py . <ethrex clone> <ethlambda clone>              # RESULTS.md and COMMITS.md
```

Section H of the report and [`METHODOLOGY.md`](METHODOLOGY.md) give the parameters of each.

## Layout

| Path | What it holds |
|---|---|
| `report/` | The report, its verification record, the tables it uses (`generated/`), and the report as one HTML page |
| `data/life-office-4/` | Lifecycle campaign on the measurement host: one JSON line per tree, workload, block size and thread setting, with every timing sample; micro-benchmark records; one meta file per invocation; logs; summaries |
| `data/agg-office-4/`, `data/agg-office-2/` | Standalone prover benchmark on the measurement host and on a second host; `data/agg-hosts.md` compares the two |
| `data/ef/` | Execution-spec regression runs: full logs, verdict per fixture file, the commit and tree of each run, the comparison |
| `data/complexity/` | Line counts per component and per file |
| `data/runs/` | The git tree of each tree that was copied to the measurement host |
| `harness/` | The lifecycle harness and its adapters |
| `aggbench/` | The standalone benchmark of the prover |
| `scripts/` | Campaigns, analysis, table generation, line counter, regression runner |
| `m2/` | The design of milestone 2 for each alternative with every assumption taken, and the aggregation module shared by the four |
| `analysis/` | Specification-level analysis: transition and roadmap, limits per alternative, the migration path of an existing account |
| `notes/` | The implementers' working reports per branch: tests run, decisions, ambiguities found in the texts |
| `specs/` | The specifications at their pinned revisions |

Three things to know when reading `notes/`. They are working reports, written while the branches
were built: the commit hashes in them are those of working branches, and the final commits are in
`COMMITS.md`. Those written before the aggregated block was moved to IStar say "LStar" for its fork.
And the labels `a1` to `a4`, `m1`, `m2` and `base-m0` are the alternatives, the milestones and the
baseline.

## What was changed for publication

- In every text file, the paths of the workstation and of the measurement hosts, and the names of
  the hosts, were replaced by placeholders (`<checkouts>`, `<experiment>`, `/home/user`,
  `measurement-host`, `second-host`). The directory names keep the short labels of the two hosts.
  No number was touched: the summaries and the tables regenerate byte for byte from the records as
  published.
- The cache of test keys and signatures is not included; the harness and the benchmark generate it
  again.
- The note of Alternative 3 is not redistributed, because it states no licence; `specs/README.md`
  has its address and its SHA-256. The report cites it by line all the same.
- A few lines about local tooling were removed from `notes/`.

## Licences

The specification snapshots in `specs/` are redistributed under the CC0 waiver that each of them
carries. The files in `harness/` and `m2/leansphincs_aggregation.rs` are copies of files in the
ethrex branches, which are under ethrex's licence (MIT or Apache-2.0). The report, the data and the scripts of this
repository are dual-licensed under MIT or Apache-2.0, at your option.
