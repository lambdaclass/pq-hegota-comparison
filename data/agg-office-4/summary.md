# Aggregation campaign: agg-office-4

- Model name:                              AMD Ryzen 9 9950X3D 16-Core Processor
- started 2026-11-26T03:02:38Z
- finished 2026-11-26T04:41:23Z

## Batch size (leaves of 512 signatures, fan-in 16, rate 1/2, all threads)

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

- Smallest measured batch whose proof is smaller than its signatures: 64.
- Smallest measured batch verified faster than its signatures one by one on one thread: 128.
- Native verification: 95.0 microseconds per signature (median over the sweep).

## Leaf size at 2,048 signatures

| Leaf size | Proving, median s | p95 s | sd / mean | Signatures / s | Proof, bytes | Proof / raw signatures | Verify, median ms | Native verify, median ms | Verify / native | Peak memory, GiB |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 128 | 6.098 | 6.117 | 0.2% | 336 | 311,304 | 0.020 | 11.08 | 192.59 | 0.058 | 3.56 |
| 256 | 5.455 | 5.463 | 0.1% | 375 | 308,600 | 0.019 | 10.72 | 195.01 | 0.055 | 3.13 |
| 512 | 5.292 | 5.331 | 0.4% | 387 | 308,564 | 0.019 | 10.47 | 196.00 | 0.053 | 4.16 |
| 1,024 | 5.255 | 5.268 | 0.2% | 390 | 299,328 | 0.019 | 10.06 | 193.37 | 0.052 | 7.68 |
| 2,048 | 5.653 | 5.747 | 1.2% | 362 | 359,876 | 0.023 | 10.60 | 198.89 | 0.053 | 21.31 |

## Code rate at 512 signatures (log of the inverse rate)

| Rate | Proving, median s | p95 s | sd / mean | Signatures / s | Proof, bytes | Proof / raw signatures | Verify, median ms | Native verify, median ms | Verify / native | Peak memory, GiB |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1/2 | 1.224 | 1.232 | 0.3% | 418 | 323,368 | 0.082 | 9.54 | 48.51 | 0.197 | 4.09 |
| 1/4 | 1.506 | 1.518 | 0.4% | 340 | 228,276 | 0.058 | 7.26 | 49.26 | 0.147 | 4.10 |
| 1/8 | 2.103 | 2.117 | 0.3% | 243 | 191,632 | 0.048 | 6.36 | 48.58 | 0.131 | 5.24 |
| 1/16 | 3.310 | 3.318 | 0.1% | 155 | 172,660 | 0.044 | 5.95 | 49.20 | 0.121 | 8.86 |

## Prover threads at 512 signatures

| Threads | Proving, median s | p95 s | sd / mean | Signatures / s | Proof, bytes | Proof / raw signatures | Verify, median ms | Native verify, median ms | Verify / native | Peak memory, GiB |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 4.716 | 4.730 | 0.2% | 109 | 323,368 | 0.082 | 9.45 | 48.59 | 0.194 | 3.54 |
| 2 | 2.760 | 2.766 | 0.1% | 186 | 323,368 | 0.082 | 9.41 | 48.51 | 0.194 | 3.81 |
| 4 | 1.912 | 1.927 | 0.4% | 268 | 323,368 | 0.082 | 9.44 | 48.62 | 0.194 | 3.94 |
| 8 | 1.577 | 1.585 | 0.5% | 325 | 323,368 | 0.082 | 9.47 | 48.26 | 0.196 | 4.02 |
| 16 | 1.232 | 1.238 | 0.3% | 416 | 323,368 | 0.082 | 9.46 | 48.54 | 0.195 | 4.09 |
| default | 1.224 | 1.232 | 0.3% | 418 | 323,368 | 0.082 | 9.54 | 48.51 | 0.197 | 4.09 |

## 4,096 signatures, leaves at rate 1/2 and nodes at rate 1/8

| Rates | Proving, median s | p95 s | sd / mean | Signatures / s | Proof, bytes | Proof / raw signatures | Verify, median ms | Native verify, median ms | Verify / native | Peak memory, GiB |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1/2, 1/8 | 11.237 | 11.259 | 0.1% | 365 | 188,032 | 0.006 | 7.89 | 387.68 | 0.020 | 4.16 |
