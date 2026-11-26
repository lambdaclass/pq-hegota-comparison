# Verification of REPORT.md

Scope: sections B, C, D, G and H line by line, and "Transition tests" of E. Sections A, F and the rest of E were not checked; the list of missing results cites one paragraph of E (line 999). Line numbers are those of `report/REPORT.md` (1,262 lines). Paths are relative to the root of the experiment's repository unless they name the ethrex or ethlambda clone.

Counts: **wrong 2**, **unsupported 2**, **imprecise 17**. A list of results that are in the data and absent from the findings follows the three classes.

## Status of each item (added when the corrections were applied)

Everything below this section is the check as it was written, against the revision of `REPORT.md` that had 1,262 lines. The current revision applies it as follows; line numbers below no longer match.

| Item | What was done |
|---|---|
| W1 | Section B rewritten from a tally of the two logs: 34 cases in 6 files, 15 with less gas and 19 with more, the three files named, and what the code says of a precompile's address and of a failed call. The correction proposed below says "in most of these cases the block uses 2,900 gas less"; the tally gives 15 cases with less and 19 with more, and the report uses the tally. Listed as an open point in section G. |
| W2 | The paragraph on stateless execution of section C rewritten per alternative. |
| U1 | The cause is stated as inferred in section C, in finding 26, in the limitations and in the open points. |
| U2 | The limitation now says every tree, the baseline included, and what was examined for the pool's total. |
| I1, I2, I3 | Findings 7, 19 and 22 and their paragraphs in sections B and C carry the qualifications. |
| I4 | Section D says that only the milestone-2 change of Alternatives 1 and 3 required the decoding commit in this client. |
| I5 | Section H cites the fork commits that are on the four branches, and the ones the counts were taken on. |
| I6, I8, I13 | The three columns are relabelled in the report and in the scripts that generate the tables; the text says which values are computed and that the one-thread pipeline keeps its state-root pool. |
| I7, I9, I10, I11, I12, I14, I15, I16, I17 | Each sentence corrected as proposed. |
| Missing 1 | New finding 27 (capacity bounded by proving time). |
| Missing 2, 3 | Findings 4 and 10 name the ends; new finding 28 (block bytes per transaction at milestone 2). |
| Missing 4 | Finding 39 states that the change of price reaches signed transactions. |
| Missing 5 | Finding 37 gives the consensus client's lines. |
| Missing 6 | New finding 31. |
| Missing 7 | Section B (with W1). |
| Missing 8, 9 | New findings 29 and 30. |
| Missing 10 | New limitation "Values that milestone 2 does not update everywhere". |

The findings after number 26 are renumbered: 27 to 39 of the checked revision are 32 to 44 now.

## Wrong

### W1. The three fixture files that "differ in gas used" are not the three the report names (lines 171 and 1138)

- **As written (171):** "and 3 differ in gas used. Those three files are tests of calls to low addresses that are not precompiles on the baseline (`precompile_warming` for address `0x14`, `precompile_absence`, `precomps_eip2929`), and the implementation of Alternative 2 places its three verifier precompiles at `0x12`, `0x13` and `0x14`, which makes those addresses warm".
- **Source:** `data/ef/a2-m1.log` (and `a2-m2.log`, identical), classified with `parse_log` and `classify` of `scripts/ef-regression-compare.py`, which is what produced `data/ef/comparison.json`.
  - The three files classified "gas used differs" are `for_amsterdamtobogotaattime15k/.../precompile_warming.json`, `for_bogota/ported_static/stPreCompiledContracts/.../precomps_eip2929_cancun.json` and `for_bogota/ported_static/stSpecialTest/.../failed_tx_xcf416c53_paris.json`.
  - `precompile_absence.json` is not one of them: its first error is the transactions root, so it is among the 1,067. It does hold 3 cases with a gas mismatch.
  - `precompile_warming` fails for the three addresses `0x12`, `0x13` and `0x14` (3 cases, each "Used 27,218, Expected 30,118"), not for `0x14` alone.
  - The classification is by the first error of a file. A gas mismatch appears in 6 files, not 3: the three above plus `precompile_absence.json` (3 of 6 failing cases), `call_precompile_range_boundaries.json` (4 of 44) and `frontier/precompiles/precompiles.json` (1 of 23), all three counted under the transactions root.
  - The "warm address" reading fits the cases that use less gas than expected (2,900 less in `precompile_warming` and in 4 cases of `precomps_eip2929_cancun`, 8,700 less in `failed_tx_xcf416c53_paris`). It does not fit the other 18 cases of `precomps_eip2929_cancun`, which use 1,994,195 to 2,098,852 gas more than expected (for example "Used 2,177,795, Expected 183,600"), nor the case of `precompiles.json` (47,100 more).
- **Correction:** "and 3 have a gas mismatch as their first error: `precompile_warming` (addresses `0x12`, `0x13` and `0x14`), `precomps_eip2929_cancun` and `failed_tx_xcf416c53_paris`. Three more files, counted under the transactions root, also hold cases with a gas mismatch (`precompile_absence`, `call_precompile_range_boundaries`, `precompiles`). In most of these cases the block uses 2,900 gas less per call than the fixture expects; in 18 cases of `precomps_eip2929_cancun` it uses about 2 million gas more. The implementation places its verifier precompiles at `0x12`, `0x13` and `0x14`; the differences were not traced." Line 1138 ("The three fixture files ... have an explanation that was read from the failing cases") needs the same change, since the explanation does not cover the cases that use more gas.

### W2. The stateless guest is not "unchanged from milestone 1 on every branch" (line 536)

- **As written:** "The stateless guest of the client is unchanged from milestone 1 on every branch: it rejects a block with leanSPHINCS signatures, in Alternative 4 whenever the verification code is not linked into its build. In Alternative 2 it also rejects a block with a stripped frame or a non-empty aggregate proof."
- **Source:**
  - `data/complexity/a2-m2.json` and the report's own table (line 848): "Other (stateless guest)" is +48 / -4 production lines for Alternative 2 at milestone 2, and +1 / -0 for Alternatives 1 and 3. `git diff --stat f9256461a a696cc0dc -- crates/guest-program` in the ethrex clone: 2 files, +120 -4.
  - `notes/a2-m2-report.md`, section 4: "New: guest | `reject_unverified_aggregate_proof`, empty-proof injection". Line 780 of the report itself lists "the guest's rejection" among the new parts of Alternative 2.
  - For Alternative 2 at milestone 1 no guest code rejects anything (the milestone-1 cell is empty, line 814). A block with a leanSPHINCS proof frame fails in the guest because the precompile "fails every call" in a build without the `leansphincs` feature (`crates/vm/levm/src/precompiles.rs` at `f9256461a`). That is the same condition as the one the sentence states for Alternative 4 only.
- **Correction:** "The stateless guest's treatment of leanSPHINCS signatures does not change at milestone 2 in Alternatives 1, 3 and 4 (one line in 1 and 3). In Alternative 2 milestone 2 adds a rejection of a block with a stripped frame or a non-empty aggregate proof (+48 / -4 lines). In Alternatives 2 and 4 the guest refuses a leanSPHINCS signature whenever the verification code is not linked into its build; in Alternatives 1 and 3 it refuses a block that declares dependencies."

## Unsupported

### U1. "The prover is bound by memory bandwidth" is an inference, and finding 26 labels it measured (lines 495, 1100, 1124)

- **As written:** 495: "The prover is therefore bound by memory bandwidth and not by cores, and two machines with the same processor differ by a quarter because of their memory." 1100: "The prover is bound by memory bandwidth: ... (measured, standalone benchmark)." 1124: "The prover is bound by memory bandwidth, so the proving times hold for that machine".
- **Source:** the two measured facts hold (`data/agg-office-4/summary.json` against `data/agg-office-2/summary.json`: proving on all threads is 22.4% to 24.6% slower on the replica from 128 signatures up; 16 threads are 3.83 times faster than one). The cause is not measured anywhere: no bandwidth measurement, no run with the memory changed. `data/agg-hosts.md` introduces the sentence with "Reading:". The two hosts also differ in installed memory (60 against 123 GiB in `free -g`), swap (99 GiB against none), one CPU flag (`rdseed` is absent from the replica's `lscpu` flags) and the benchmark binary (different SHA-256 in the two `meta.txt`). The memory modules and their speed are stated in `data/agg-hosts.md` only; no raw record of them is in the data.
- **Correction:** state the observation and mark the cause as a reading: "the gap grows with the number of threads while the one-thread quantities agree, which is what a limit in memory bandwidth would give; the experiment did not measure the cause". In finding 26 keep "(measured)" for the two numbers and add "the cause is inferred".

### U2. The EIP-7825 limitation singles out Alternatives 1, 2 and 3; the data say the same of every tree (line 1137)

- **As written:** "The gas cap of EIP-7825 on a frame transaction is enforced at execution and not at pool admission in Alternatives 1, 2 and 3".
- **Source:** every `data/life-office-4/*.results.jsonl` record carries the limit "EIP-7825 transaction gas cap" with `enforced_at` = "execution of the transaction, by the builder and at import; pool admission does not check it", for the nine labels, `base-m0`, `a4-m1` and `a4-m2` included (the text comes from the generic `lifecycle.rs`). The admission check of the gas cap in `crates/blockchain/blockchain.rs` is the same code at `c9d292a49`, `897a4fc9e`, `f9256461a` and `cec632319`. The only source for excepting Alternative 4 is one clause of `notes/a4-m1-decisions.md`, entry 5 ("keeps enforcing it where it did, in the VM and on admission"), which says "where it did", that is, as the baseline.
- **Correction:** either "in every tree, the baseline included" or cite the check that Alternative 4 adds at admission. The second half of the sentence ("no implementation bounds the signature bytes that the pool holds in total") is documented for Alternatives 1, 3 and 4 (`notes/a4-m1-decisions.md`, entry 27) and not for Alternative 2.

## Imprecise

Ordered by how much each bears on the comparison; the first four concern wording that favours Alternative 1.

### I1. Finding 22 compares import per transaction between blocks of 385 and of about 3,500 transactions (lines 752 and 1096)

- **As written (1096):** "Per transaction, the fullest block imports in 17.9 to 18.2 µs in Alternatives 1, 3 and 4 and in 43.3 µs in Alternative 2".
- **Source:** the cells recompute (`add_block_median_ms / included`, transfer, `max`: 18.20, 43.26, 17.95, 18.20). The difference is the one proof verification spread over 385 transactions in place of 2,989 to 3,591: at 256 transactions the four import in 14.23 to 14.57 ms, 55.6 to 56.9 µs per transaction, with Alternative 2 inside the range.
- **Correction:** add to the finding "the difference comes from the number of transactions over which one proof verification is spread; at 256 transactions the four import in 14.23 to 14.57 ms".

### I2. "A liveness risk for the four alike" (lines 746 and 1093)

- **As written (1093):** "which is a liveness risk for the four alike".
- **Source:** the absence of a bound or a deadline is common to the four (`notes/a1-m2-report.md` section 6, `notes/a2-m2-report.md` section 7, `notes/a4-m2-report.md` section 7). The exposure is not alike under the provisional values: the proof of the fullest block takes 968 ms in Alternative 2 and 7,613 to 9,296 ms in Alternatives 4, 1 and 3 (`build_median_ms`), and the block gas limit admits about 400 proofs in Alternative 2 against 6,666, 6,060 and 4,528 dependencies in Alternatives 1, 3 and 4 (`limits` of the `max` records, not enforced).
- **Correction:** "none of the four has the mechanism; under the provisional values the proof of a full block takes about 1 s in Alternative 2 and 7.6 to 9.3 s in the other three".

### I3. An estimate for Alternative 1 is set against a measurement of Alternative 2 (lines 252 and 1078)

- **As written (252):** "the pipeline import of 256 transactions would take about 6.17 ms in Alternative 1, 6.06 ms in Alternative 3 and 7.65 ms in Alternative 4 (estimated), against the 6.69 ms measured for Alternative 2."
- **Source:** the arithmetic is right (30.981 - 26.072 + 1.261 = 6.170; 30.952 - 26.152 + 1.261 = 6.060; 32.312 - 25.930 + 1.267 = 7.648). The 32-thread figure is a batch of 256 verifications of 16 distinct signatures on an idle pool (`*.meta.*.json`, `verify_distinct_signatures`), so the estimate is a lower bound: it assumes that verification shares no thread with execution, which the measured figure of Alternative 2 does not.
- **Correction:** "at best about 6.17 ms ...", and say that the estimate is a lower bound that is not comparable to within its 0.5 ms distance from the measured 6.69 ms.

### I4. The decoding commit of the consensus client is charged to no alternative, although only one change needed it (lines 902 and 907)

- **As written (907):** "The commit that adds it changes no container, and it is charged to no alternative".
- **Source:** `notes/consensus-client-variants.md`: the commit (23 files, +657 -140) exists on the branch of Alternatives 1 and 3 only; "A2 M2 escapes fork-aware decoding in ethlambda only because an appended field lengthens the fixed part, which is the same byte-sniffing shortcut"; "Both, vs `pq-el-devnet-0`: 40 files, +1641 -296". The rule is the notes' recommendation and the report states it, but it does not say that in this client the milestone-2 change of Alternatives 1 and 3 is the only one that could not be made without it.
- **Correction:** add "in this client only the milestone-2 change of Alternatives 1 and 3 required it (with it that change is 40 files, +1641 -296); Alternative 2's appended field avoided it by a shortcut that a client with fork machinery would not use".

### I5. The IStar fork commits that section H cites are not on the branches that its table names (line 1185)

- **As written:** "The commits that add the IStar fork are `d55b54947`, `57c26b17f`, `ee703f6f1` and `0de02f663`."
- **Source:** ethrex clone, `git merge-base --is-ancestor`: none of the four is an ancestor of `eip-8504-proof-frames`, `eip-8141-proof-frames`, `eip-8141-leansphincs-signature-list` or `eip-8141-segregated-claims`. They are on `pqx-a1-m2`, `pqx-a2-m2`, `pqx-a3-m2` and `pqx-a4-m2`. The commits with the same patch id on the named branches are `eb4b67bad`, `cb9d8f676`, `d287a35e2` and `d571e66d7` (same `--shortstat`: 6 files +186 -5, 5 files +186 -4, 6 files +186 -5, 6 files +224 -4), so no count changes.
- **Correction:** cite `eb4b67bad`, `cb9d8f676`, `d287a35e2` and `d571e66d7`, or say that the cited commits are on the working branches. Also: `bogota-devnet-2` exists in the clone as `origin/bogota-devnet-2` only, while the section says that the branches are local.

### I6. "Pool bytes of those transactions" is computed, and the report presents it as measured (lines 227, 562, 1099 and the six fullest-block tables)

- **Source:** `scripts/life-analyze.py`: `pool_bytes_for_included = peer_exchange_bytes_one_transaction * included`. It is the size of the peer form of one transaction times the count, not a measurement of what the pool holds.
- **Correction:** label the column and finding 25 "computed: the peer form of one transaction times the transactions included" (27.262 MiB = 8,073 × 3,541 / 2^20).

### I7. Admission statistics are over transactions, not over the 30 iterations (lines 181, 1164 and the column "Iterations")

- **Source:** in `*.results.jsonl`, `timings_ns.admission_rpc_per_transaction.count` and `admission_peer_per_transaction.count` are 30 × the transactions offered (for example 230,670 for the baseline's fullest transfer block, 7,680 at 256); the other three timings have 30 samples. The median, the 95th percentile and the standard deviation recompute from the raw samples for all 1,710 timing series. At the fullest block the samples cover the transactions offered, which for Alternative 4 at milestone 1 are 2,998 where 270 are included.
- **Correction:** in both "Statistics" items add "for admission, over every transaction offered in the 30 iterations".

### I8. "The gas limit alone admits" is computed, inside lists that are labelled measured (lines 222 and 284, and the column)

- **Source:** `capacity.gas_limited_transactions` is the gas limit over the gas of one transaction (200,000,000 / 66,878 = 2,990.5); no block of 2,990 transactions was built at milestone 1.
- **Correction:** "(computed: the gas limit over the gas of one transaction)".

### I9. Finding 12 attributes all 1,100 failing Hegotá files of Alternative 2 to the encoding (line 1083)

- **Source:** `data/ef/comparison.json`, `for_bogota`: 1,060 transactions root, 38 another rejection reason, 2 gas used (first error of each file).
- **Correction:** "1,100 fail on Alternative 2, 1,060 of them on the transactions root".

### I10. "Within about 3%" (line 493)

- **Source:** the largest one-thread differences between the two hosts are +3.6% (native verification at 4,096 signatures, 384.48 against 398.20 ms, and at leaves of 1,024, 193.37 against 200.27 ms). Proof verification is within 1.6% and one-thread proving within 2.3%.
- **Correction:** "within 4%" or "within 3.6%".

### I11. "Each run records the hashes of the files it was built from" (line 1188)

- **Source:** the three hashes are right (checked in the nine measured commits and in `harness/`). The meta files record `lifecycle_rs_sha256`, `checks_rs_sha256` and `adapter_rs_sha256`; the hash of `mod.rs` is not recorded by any run.
- **Correction:** "Each run records the hashes of `lifecycle.rs`, `checks.rs` and its adapter."

### I12. 7,913 bytes in the text, 7,912 in the table (lines 224 and 217)

- **Source:** `block_bytes_per_tx` of `a4-m1`, transfer, `max` is 7,912 (table); the 7,913 is `one_transaction_consumes` of the EIP-7934 entry in `limits`. The bounds 1,053, 1,055, 1,063 and 1,060 are those of `limits` and are right with either value.
- **Correction:** use one of the two and name it.

### I13. "Import, pipeline, one thread" keeps a state-root pool of 17 threads (lines 182, 253 and the column)

- **Source:** `*.meta.*.json` of the one-thread runs: `RAYON_NUM_THREADS` "1", `block_pipeline_execution_threads` 1, `state_root_pool_threads` 17. Section H says it (line 1161); section B does not, and line 253 argues "on one thread" from that column.
- **Correction:** in section B, "one execution thread; the state root keeps its own pool of 17 threads". The sequential path is the measurement on one thread.

### I14. "The declaration, the wrapper, the pool and `eth/73` are reused unchanged" (line 779)

- **Source:** the table above it (line 770) says "unchanged, except the gas checks"; `data/complexity/a1-m2.json` has Mempool +18 / -8; `notes/a1-m2-report.md` section 4: "`mempool.rs`: `PendingTxFilter`, `transaction_intrinsic_gas` | modified (take the fork)".
- **Correction:** "the pool is reused except for its gas checks".

### I15. "The three tables show the largest proofs of the campaign" (line 656)

- **Source:** by signatures covered, yes (4,352 and 4,480). By bytes, the largest proofs of the campaign are those of the 256-transaction rows of the same workload, which the tables do not show: 324,456 bytes (Alternative 4) and 323,752 bytes (Alternative 3) (`block_aggregate_proof_bytes`).
- **Correction:** "the proofs that cover the most signatures".

### I16. "Sizes and times grow in proportion to the number of transactions in every alternative" (line 377)

- **Source:** the same table: Alternative 4 is built in 7.65 ms at 256 transactions and 16.21 ms at 270; the pipeline has a fixed cost (0.60 to 0.75 ms for one transaction).
- **Correction:** "grow about linearly, except the construction of Alternative 4's fullest block (section B)".

### I17. Consensus-client tests "on each branch" (line 911)

- **Source:** `notes/consensus-client-variants.md`: 4,011, 4,027 and 4,010 are right for the branches of Alternative 4, of Alternatives 1 and 3 at milestone 2, and of Alternative 2. For the milestone-1 state of Alternatives 1 and 3 (`pq-el-devnet-0` at `7aef8bd7`) the notes say "not re-run".
- **Correction:** "on the head of each branch".

## Results in the data that the findings do not state

The disclosure (line 13) says that a result against Alternative 1 is stated in its section and again in section G. These are in the data or the notes and not in the findings.

1. **Capacity against proving time (against Alternatives 1, 3 and 4).** Finding 13 gives 3,541, 3,591 and 2,989 transfers and finding 18 gives 8.9, 9.3 and 7.6 s; no finding joins them. With the budgets of section C (about 400 signatures in one second, about 800 in two, line 434), a builder with such a budget fits about as many leanSPHINCS transfers in Alternatives 1, 3 and 4 as the 385 of Alternative 2, whose bound is gas. The limitation "No build deadline" (line 1127) says that the harness has no deadline, not what follows for finding 13.
2. **Alternative 1 has the slowest admission at both milestones.** Milestone 1: 193.4 µs by RPC and 144.9 µs from a peer, against 164.4 and 119.9 µs in Alternative 4 (29 and 25 µs more). Milestone 2: 178.4 and 127.5 µs against 163.6 and 117.4 µs. Finding 10 gives the range without naming the ends.
3. **Alternative 1 has the largest transaction between peers and the largest block per transaction.** 8,073 bytes from a peer (108 more than submitted, against 3 more in Alternatives 2 and 4); 7,961 block bytes per transaction at milestone 1; at milestone 2, 303 bytes per transaction against 236 (Alternative 3) and 269 (Alternative 4), and a fullest block of 1.023 MiB with 3,541 transactions against 0.808 MiB with 3,591. Finding 4 gives ranges, and no finding gives the block size of milestone 2.
4. **The price change at IStar reaches signed transactions (Alternatives 1 and 3).** Section E has it (line 999: `max_gas` of signed transactions changes; a transaction that declares one dependency 17 times or more pays more). `notes/a1-m2-report.md` section 3 adds that such a transaction "could become invalid with a tight `max_fee`". Finding 34 states the saving only.
5. **Consensus-client lines over both milestones.** Alternatives 1 and 3: 42 files, +2759 -131 against the base with the decoding commit, or +1317 -34 and +1015 -187 without it; Alternative 2: +1279 -29; Alternative 4: +1285 -35 (`notes/consensus-client-variants.md`). Finding 32 counts the changes, not the lines.
6. **Alternative 2: a stripped transaction cannot return to the pool after a reorg**, because its signature is gone (`notes/a2-m2-report.md` section 3). Not in the report.
7. **Alternative 2: gas of calls to `0x12`-`0x14` differs from the fixtures in 6 files**, by up to about 2.1 million gas in a case (W1).
8. **Peak memory of the node in the lifecycle.** `memory.peak_resident_bytes`: 0.55 to 0.62 GiB on the baseline and at milestone 1; 4.56 to 4.69 GiB at milestone 2 in Alternatives 1, 3 and 4, and 3.29 GiB in Alternative 2. The report gives memory for the standalone prover only.
9. **One-time setup of the prover**: 0.72 to 0.77 s (`setup_s` in `data/agg-office-4/summary.json`), outside every proving time. Not mentioned.
10. **Alternatives 1 and 3 at milestone 2 do not thread the fork everywhere**: the L2 sequencer's gas pre-check, the `gas` that RPC shows for a pending transaction, `eth_feeHistory` rewards, the tip estimator and prewarm ordering keep Hegotá's values (`notes/a1-m2-report.md` section 6). Not in the limitations.

## Checked and found correct

- **Pipeline of the numbers.** `report/generated/` regenerates byte for byte from `data/life-office-4/summary.json` and `data/complexity/` with `scripts/report-tables.py` (written to a scratch directory). The 342 rows of `summary.json` equal the flattening of the raw records. The statistics of all 1,710 timing series recompute from the raw samples (median, nearest-rank 95th percentile, sample standard deviation). The 26 rows of each `data/agg-office-*/summary.json` recompute from the raw lines.
- **Section B.** 14 tables: 7 identical to `tables-lifecycle-m1.md` or `tables-scaling-m1.md`; the 3 fullest-block tables equal the generated ones with the proof column removed; the micro-benchmark table equals `*.microbench.jsonl`; the table of verification stages equals the `verification` entries of the meta files; the fixture table equals `data/ef/comparison.json`; the fault table agrees with the adapter notes. 223 numbers in the prose: all found or recomputed, except those of W1 and I12. Among them: test counts and ignored tests (`notes/istar-*.md`), the twelve checks and the migration gas on the host (`logs/*.checks.log`: 12 passed on the nine trees; 133,110; 523,904, 519,009, 523,125, 68,977), receipts of the contract call, the EIP-7934 bounds, 181,943,360, the three estimates of parallel verification, 5.70 to 6.74 ms, the 5% claim (largest difference 4.82%) and the order of the alternatives, the reference workload (98.93; 97.36 to 101.80).
- **Section C.** 19 tables: the batch table is identical to `data/agg-office-4/summary.md`; the leaf, rate, thread and two-rate tables equal `summary.json` cell by cell; 10 are identical to the generated milestone-2 tables; the side-by-side table recomputes in every cell; the two-host table equals `data/agg-hosts.md`; the fault table and the table of milestone-1 code agree with the notes. 337 numbers in the prose: all found or recomputed (W2, I10 and I15 aside). Among them: the two-host percentages, 386 to 398 signatures per second, the per-transaction import times, the admission differences (15.0, 13.8, within 2 µs), 94.8 to 101.6 µs, the migration gas at IStar (58,544, 519,009, 57,765, 68,977), the test counts of milestone 2 (34, 44, 34, 28 with their splits). The aggregation module is the same file on the four tips and in `m2/`.
- **Section D.** 5 tables: the two component tables are identical to `tables-complexity.md`; the fork table and the table of totals recompute from the JSON files (milestone 2 plus the fork commit equals the total in every category and tree); the consensus table equals the notes and `git diff --shortstat` in the ethlambda clone. 77 numbers in the prose: all right. The totals of the eight counts equal `git diff --shortstat` in the ethrex clone, except one line added and one deleted in one test file of Alternative 4 at milestone 1 (+9,862 -2,133 by git, +9,861 -2,132 in the JSON).
- **Section E, "Transition tests".** 1 table and 15 numbers: all equal the implementation notes (519,153 and 53,793; 513,009; 515,534 and 50,174; 60,878; 465,360; 7,947, 208, 897 and 202,232) and the harness (block sizes). The test of Alternative 1 was read in the code and asserts what the paragraph says.
- **Section G.** 39 findings: every number is right; the remarks are W1 (through line 1138), U1, U2, I1, I2, I3, I6 and I9. The limitations agree with the notes, U2 aside.
- **Section H.** Machine and build facts equal the meta files and `data/agg-office-4/meta.txt` (processor, kernel, memory bytes, compilers, LLVM, profile, flags, no debug assertions, leanVM revision). The ten commits of the table resolve, and the nine tree hashes equal `git rev-parse <commit>^{tree}` and `data/runs/*.source.txt`; every tree was copied before its measurement started. The measured milestone-1 trees differ from the counted ones by the five harness paths only. The regression runs used the commits and trees that the section says. The two toolchain commits have one tree and the baseline as parent. The ethlambda branches are at the commits cited. Parameters equal the meta files and the campaign logs (27 clean lifecycle steps; 8 discarded attempts of the standalone benchmark, 3 at 256 and 5 at 512; 26 configurations). The commands equal `scripts/`. The gate is described as `scripts/quiet.sh` implements it. Remarks: I5, I11.
- **Consistency.** Capacities, gas per transaction, block sizes, construction and import times, the proving rate, line totals and consensus counts have the same value wherever they appear in B, C, D, G and H. The two values of the gas of a transfer in Alternatives 1 and 3 (521,805 for one transaction, 521,803 per transaction of the fullest block) are both in the data.

## Not checked, and why

- **Tests were not run** (no builds or tests in this check). Test counts, lint results and the behaviour that the suites assert come from the implementation notes; only the twelve checks have logs in the data.
- **Memory modules and frequency scaling** (lines 486, 1150, 1152): "2 × 32 GB DDR5 at 4800 MT/s", "4 × 32 GB at 3600 MT/s", "amd-pstate active" and "EPP performance" are in `data/agg-hosts.md` only. The meta files confirm the governor (`powersave`) and the total memory.
- **The replica's compiler**: `data/agg-office-2/meta.txt` prints rustc 1.95.0 at the first start and 1.97.1 at the restart, with the same binary hash; `rustc.txt` and `aggbench/rust-toolchain.toml` say 1.97.1. Taken as 1.97.1.
- **Per-component attribution of lines** was not recomputed; only the totals were compared with git.
- **Fault variants of milestone 1 for Alternatives 1, 2 and 3** were compared with the summary of `notes/harness-report.md`, not with the adapters' code.
- **Sections A and F and the rest of E** are outside this check.
