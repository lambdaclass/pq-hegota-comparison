# Aggregation campaign: agg-office-2

- Model name:                              AMD Ryzen 9 9950X3D 16-Core Processor
- started 2026-11-26T03:09:36Z
- finished 2026-11-26T04:50:58Z

## Batch size (leaves of 512 signatures, fan-in 16, rate 1/2, all threads)

| Signatures | Leaves | Proving, median s | p95 s | sd / mean | Signatures / s | Proof, bytes | Proof / raw signatures | Verify, median ms | Native verify, median ms | Verify / native | Peak memory, GiB |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 0.039 | 0.042 | 6.0% | 25 | 202,200 | 26.124 | 7.26 | 0.10 | 75.656 | 0.24 |
| 2 | 1 | 0.043 | 0.047 | 7.9% | 47 | 214,088 | 13.830 | 7.27 | 0.19 | 37.875 | 0.25 |
| 4 | 1 | 0.048 | 0.052 | 6.6% | 84 | 231,848 | 7.489 | 7.26 | 0.38 | 19.008 | 0.28 |
| 8 | 1 | 0.051 | 0.062 | 6.5% | 156 | 223,204 | 3.605 | 7.55 | 0.75 | 10.045 | 0.31 |
| 16 | 1 | 0.077 | 0.085 | 3.9% | 207 | 224,280 | 1.811 | 7.85 | 1.51 | 5.197 | 0.43 |
| 32 | 1 | 0.121 | 0.137 | 5.9% | 265 | 272,320 | 1.099 | 7.91 | 3.02 | 2.617 | 0.67 |
| 64 | 1 | 0.214 | 0.217 | 1.4% | 299 | 290,784 | 0.587 | 8.50 | 6.09 | 1.395 | 0.99 |
| 128 | 1 | 0.383 | 0.388 | 0.5% | 334 | 300,956 | 0.304 | 8.80 | 12.36 | 0.712 | 1.69 |
| 256 | 1 | 0.745 | 0.748 | 0.3% | 344 | 310,840 | 0.157 | 9.14 | 24.19 | 0.378 | 3.08 |
| 512 | 1 | 1.525 | 1.534 | 0.3% | 336 | 323,368 | 0.082 | 9.53 | 49.43 | 0.193 | 4.10 |
| 1,024 | 2 | 3.277 | 3.289 | 0.6% | 312 | 300,768 | 0.038 | 10.05 | 96.94 | 0.104 | 4.12 |
| 2,048 | 4 | 6.549 | 6.563 | 0.1% | 313 | 308,564 | 0.019 | 10.50 | 197.73 | 0.053 | 4.13 |
| 4,096 | 8 | 13.132 | 13.156 | 0.3% | 312 | 320,520 | 0.010 | 11.00 | 398.20 | 0.028 | 4.17 |

- Smallest measured batch whose proof is smaller than its signatures: 64.
- Smallest measured batch verified faster than its signatures one by one on one thread: 128.
- Native verification: 95.5 microseconds per signature (median over the sweep).

## Leaf size at 2,048 signatures

| Leaf size | Proving, median s | p95 s | sd / mean | Signatures / s | Proof, bytes | Proof / raw signatures | Verify, median ms | Native verify, median ms | Verify / native | Peak memory, GiB |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 128 | 7.455 | 7.562 | 0.7% | 275 | 311,304 | 0.020 | 11.10 | 193.53 | 0.057 | 3.55 |
| 256 | 6.675 | 6.756 | 0.5% | 307 | 308,600 | 0.019 | 10.78 | 195.00 | 0.055 | 3.14 |
| 512 | 6.549 | 6.563 | 0.1% | 313 | 308,564 | 0.019 | 10.50 | 197.73 | 0.053 | 4.13 |
| 1,024 | 6.565 | 6.582 | 0.2% | 312 | 299,328 | 0.019 | 10.22 | 200.27 | 0.051 | 7.70 |
| 2,048 | 6.578 | 6.607 | 0.2% | 311 | 359,876 | 0.023 | 10.65 | 195.51 | 0.054 | 21.79 |

## Code rate at 512 signatures (log of the inverse rate)

| Rate | Proving, median s | p95 s | sd / mean | Signatures / s | Proof, bytes | Proof / raw signatures | Verify, median ms | Native verify, median ms | Verify / native | Peak memory, GiB |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1/2 | 1.525 | 1.534 | 0.3% | 336 | 323,368 | 0.082 | 9.53 | 49.43 | 0.193 | 4.10 |
| 1/4 | 1.866 | 1.876 | 0.3% | 274 | 228,276 | 0.058 | 7.29 | 50.19 | 0.145 | 4.10 |
| 1/8 | 2.599 | 2.607 | 0.2% | 197 | 191,632 | 0.048 | 6.39 | 48.97 | 0.130 | 5.25 |
| 1/16 | 4.071 | 4.083 | 0.2% | 126 | 172,660 | 0.044 | 5.98 | 48.74 | 0.123 | 8.86 |

## Prover threads at 512 signatures

| Threads | Proving, median s | p95 s | sd / mean | Signatures / s | Proof, bytes | Proof / raw signatures | Verify, median ms | Native verify, median ms | Verify / native | Peak memory, GiB |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 4.824 | 4.850 | 0.3% | 106 | 323,368 | 0.082 | 9.48 | 49.86 | 0.190 | 3.53 |
| 2 | 2.951 | 2.954 | 0.2% | 173 | 323,368 | 0.082 | 9.47 | 48.89 | 0.194 | 3.82 |
| 4 | 2.157 | 2.160 | 0.1% | 237 | 323,368 | 0.082 | 9.46 | 48.67 | 0.194 | 3.94 |
| 8 | 1.836 | 1.850 | 0.8% | 279 | 323,368 | 0.082 | 9.53 | 48.72 | 0.196 | 4.02 |
| 16 | 1.498 | 1.526 | 0.7% | 342 | 323,368 | 0.082 | 9.53 | 48.94 | 0.195 | 4.09 |
| default | 1.525 | 1.534 | 0.3% | 336 | 323,368 | 0.082 | 9.53 | 49.43 | 0.193 | 4.10 |

## 4,096 signatures, leaves at rate 1/2 and nodes at rate 1/8

| Rates | Proving, median s | p95 s | sd / mean | Signatures / s | Proof, bytes | Proof / raw signatures | Verify, median ms | Native verify, median ms | Verify / native | Peak memory, GiB |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1/2, 1/8 | 13.843 | 13.859 | 0.1% | 296 | 188,032 | 0.006 | 7.95 | 392.05 | 0.020 | 4.17 |
