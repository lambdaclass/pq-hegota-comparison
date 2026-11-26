# Results

Every table is built from the recorded data by `scripts/results-docs.py`; no number is typed by hand.
Lifecycle measurements: one machine (see METHODOLOGY.md), block gas limit 200,000,000, 30 timed iterations
after 3 warm-up iterations at every block size. Times are given as median (95th percentile; standard
deviation). Milestone 1 runs at the Hegotá fork, milestone 2 at IStar. Each alternative runs under its own
proposal's provisional constants; nothing is normalized across alternatives.

## Transfer

### The fullest block the builder makes

|  | Fork | Transactions included | The gas limit alone admits (computed) | What stopped the builder | Gas per transaction | Block gas used | Block, bytes | of which signatures beside the transactions | of which aggregate proof | Block, MiB | Block bytes per transaction | Peer form of those transactions, MiB (computed) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline (secp256k1) | Hegota | 7,677 | 7,681 | block gas limit | 26,038 | 99.9% | 1,397,872 | 0 | 0 | 1.333 | 182 | 1.332 |
| Alternative 1, milestone 1 | Hegota | 383 | 383 | block gas limit | 521,803 | 99.9% | 3,049,758 | 2,964,420 | 0 | 2.908 | 7,961 | 2.949 |
| Alternative 2, milestone 1 | Hegota | 385 | 385 | block gas limit | 519,009 | 99.9% | 3,061,408 | 0 | 0 | 2.920 | 7,950 | 2.919 |
| Alternative 3, milestone 1 | Hegota | 383 | 383 | block gas limit | 521,024 | 99.8% | 3,022,181 | 2,964,420 | 0 | 2.882 | 7,889 | 2.922 |
| Alternative 4, milestone 1 | Hegota | 270 | 2,990 | MAX_BLOCK_WITNESS_BYTES, on the block's claim_witnesses | 66,876 | 9.0% | 2,136,939 | 2,089,800 | 0 | 2.038 | 7,912 | 2.040 |
| Alternative 1, milestone 2 | IStar | 3,541 | 3,543 | block gas limit | 56,444 | 99.9% | 1,072,402 | 0 | 299,736 | 1.023 | 303 | 27.262 |
| Alternative 2, milestone 2 | IStar | 385 | 385 | block gas limit | 519,009 | 99.9% | 372,225 | 0 | 290,680 | 0.355 | 965 | 2.919 |
| Alternative 3, milestone 2 | IStar | 3,591 | 3,592 | block gas limit | 55,664 | 99.9% | 847,102 | 0 | 322,088 | 0.808 | 236 | 27.401 |
| Alternative 4, milestone 2 | IStar | 2,989 | 2,990 | block gas limit | 66,876 | 99.9% | 805,678 | 0 | 299,832 | 0.768 | 269 | 22.579 |

Signatures beside the transactions are the witnesses a block carries outside its transactions. On Alternative 2
the signature is inside the transaction (7,740 bytes each at milestone 1), so that column is 0 there. The pool
column is the bytes peers exchange for the included transactions; it does not change at milestone 2 because
pooled transactions keep their signatures.

### Times at the fullest block

|  | Transactions | Admission by RPC, µs per transaction | Admission from a peer, µs per transaction | Block construction, ms | Import, sequential path, ms | Import, pipeline, all threads (32), ms | Import, pipeline, one execution thread, ms | Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline (secp256k1) | 7,677 | 60.8 (62.5; 5.4) | 57.9 (59.5; 5.7) | 318.15 (320.23; 2.42) | 270.96 (272.83; 1.30) | 65.95 (68.52; 1.41) | 271.79 (274.22; 1.00) | 30 |
| Alternative 1, milestone 1 | 383 | 193.4 (197.7; 4.1) | 144.9 (149.0; 11.8) | 20.98 (21.07; 0.10) | 49.21 (50.34; 0.48) | 46.23 (46.65; 0.22) | 54.32 (54.98; 0.37) | 30 |
| Alternative 2, milestone 1 | 385 | 171.7 (175.2; 3.7) | 124.4 (129.0; 9.0) | 48.53 (48.93; 0.17) | 42.62 (45.18; 0.82) | 9.51 (9.91; 0.20) | 47.58 (48.63; 0.45) | 30 |
| Alternative 3, milestone 1 | 383 | 190.6 (193.5; 5.7) | 142.1 (146.5; 8.7) | 20.09 (20.29; 0.10) | 48.80 (49.94; 0.38) | 45.97 (46.83; 0.38) | 53.28 (54.10; 0.32) | 30 |
| Alternative 4, milestone 1 | 270 | 164.4 (166.4; 3.7) | 119.9 (121.5; 4.9) | 16.21 (16.50; 0.19) | 32.82 (33.54; 0.39) | 34.28 (35.12; 0.29) | 35.23 (36.53; 0.44) | 30 |
| Alternative 1, milestone 2 | 3,541 | 178.4 (182.4; 4.6) | 127.5 (129.4; 4.6) | 8,921.97 (9,003.06; 43.32) | 64.44 (67.61; 1.09) | 51.24 (53.04; 0.81) | 73.16 (74.24; 0.68) | 30 |
| Alternative 2, milestone 2 | 385 | 173.7 (177.7; 7.1) | 125.9 (129.9; 8.1) | 968.14 (981.29; 7.07) | 16.66 (17.96; 0.90) | 15.41 (16.67; 1.04) | 18.13 (18.98; 0.60) | 30 |
| Alternative 3, milestone 2 | 3,591 | 176.8 (181.2; 8.7) | 126.7 (128.5; 8.1) | 9,296.29 (9,363.31; 27.26) | 64.45 (66.15; 0.96) | 52.26 (54.01; 0.73) | 71.60 (72.64; 0.55) | 30 |
| Alternative 4, milestone 2 | 2,989 | 163.6 (167.4; 4.6) | 117.4 (119.3; 4.1) | 7,612.61 (7,664.11; 28.92) | 54.41 (58.05; 1.32) | 40.99 (41.63; 0.53) | 57.86 (58.81; 0.70) | 30 |

### One transaction

|  | Canonical transaction, bytes | Signature bytes beside it | Submitted by RPC, bytes | Between peers, bytes | Announcement, bytes | Signatures | Gas used | Gas the builder reserves | Block with this one transaction, bytes | Empty block, bytes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline (secp256k1) | 180 | 0 | 180 | 182 | 36 | 1 | 26,038 | 122,822 | 835 | 650 |
| Alternative 1, milestone 1 | 216 | 7,740 | 7,965 | 8,073 | 71 | 1 | 521,805 | 618,597 | 8,651 | 684 |
| Alternative 2, milestone 1 | 7,947 | 0 | 7,947 | 7,950 | 37 | 1 | 519,009 | 519,009 | 8,605 | 650 |
| Alternative 3, milestone 1 | 144 | 7,740 | 7,893 | 8,001 | 71 | 1 | 521,026 | 617,854 | 8,579 | 684 |
| Alternative 4, milestone 1 | 167 | 7,740 | 7,918 | 7,921 | 37 | 1 | 66,878 | 163,746 | 8,606 | 684 |
| Alternative 1, milestone 2 | 216 | 7,740 | 7,965 | 8,073 | 71 | 1 | 56,445 | 153,237 | 202,302 | 717 |
| Alternative 2, milestone 2 | 7,947 | 0 | 7,947 | 7,950 | 37 | 1 | 519,009 | 519,009 | 202,654 | 684 |
| Alternative 3, milestone 2 | 144 | 7,740 | 7,893 | 8,001 | 71 | 1 | 55,666 | 152,494 | 204,062 | 717 |
| Alternative 4, milestone 2 | 167 | 7,740 | 7,918 | 7,921 | 37 | 1 | 66,878 | 163,746 | 202,167 | 684 |

### By block size

|  | Block size asked | Included | Block, bytes | of which aggregate proof | Block gas used | Construction, ms | Import, sequential, ms | Import, pipeline, ms | Admission by RPC, µs per transaction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline (secp256k1) | 1 | 1 | 835 | 0 | 26,038 | 0.15 | 0.14 | 0.60 | 73.1 |
| Baseline (secp256k1) | 16 | 16 | 3,567 | 0 | 416,608 | 0.71 | 0.76 | 0.76 | 59.3 |
| Baseline (secp256k1) | 64 | 64 | 12,303 | 0 | 1,666,432 | 2.48 | 2.44 | 1.30 | 58.8 |
| Baseline (secp256k1) | 128 | 128 | 23,951 | 0 | 3,332,864 | 4.82 | 4.55 | 1.82 | 59.2 |
| Baseline (secp256k1) | 256 | 256 | 47,247 | 0 | 6,665,728 | 9.54 | 8.83 | 3.01 | 59.2 |
| Baseline (secp256k1) | max | 7,677 | 1,397,872 | 0 | 199,893,726 | 318.15 | 270.96 | 65.95 | 60.8 |
| Alternative 1, milestone 1 | 1 | 1 | 8,651 | 0 | 521,805 | 0.17 | 0.24 | 0.73 | 212.3 |
| Alternative 1, milestone 1 | 16 | 16 | 128,069 | 0 | 8,348,880 | 0.99 | 2.29 | 2.61 | 196.2 |
| Alternative 1, milestone 1 | 64 | 64 | 510,198 | 0 | 33,395,448 | 3.50 | 8.43 | 8.44 | 194.0 |
| Alternative 1, milestone 1 | 128 | 128 | 1,019,702 | 0 | 66,790,824 | 6.95 | 16.81 | 15.89 | 193.2 |
| Alternative 1, milestone 1 | 256 | 256 | 2,038,710 | 0 | 133,581,672 | 13.89 | 33.23 | 30.98 | 192.8 |
| Alternative 1, milestone 1 | max | 383 | 3,049,758 | 0 | 199,850,739 | 20.98 | 49.21 | 46.23 | 193.4 |
| Alternative 2, milestone 1 | 1 | 1 | 8,605 | 0 | 519,009 | 0.24 | 0.22 | 0.62 | 189.0 |
| Alternative 2, milestone 1 | 16 | 16 | 127,857 | 0 | 8,304,144 | 2.15 | 1.99 | 1.08 | 173.5 |
| Alternative 2, milestone 1 | 64 | 64 | 509,458 | 0 | 33,216,576 | 8.14 | 7.41 | 2.29 | 172.3 |
| Alternative 2, milestone 1 | 128 | 128 | 1,018,258 | 0 | 66,433,152 | 16.15 | 14.31 | 3.75 | 170.7 |
| Alternative 2, milestone 1 | 256 | 256 | 2,035,858 | 0 | 132,866,304 | 32.28 | 28.35 | 6.69 | 171.2 |
| Alternative 2, milestone 1 | max | 385 | 3,061,408 | 0 | 199,818,465 | 48.53 | 42.62 | 9.51 | 171.7 |
| Alternative 3, milestone 1 | 1 | 1 | 8,579 | 0 | 521,026 | 0.16 | 0.24 | 0.73 | 211.4 |
| Alternative 3, milestone 1 | 16 | 16 | 126,917 | 0 | 8,336,416 | 0.94 | 2.28 | 2.60 | 191.6 |
| Alternative 3, milestone 1 | 64 | 64 | 505,590 | 0 | 33,345,592 | 3.38 | 8.39 | 8.33 | 190.5 |
| Alternative 3, milestone 1 | 128 | 128 | 1,010,486 | 0 | 66,691,112 | 6.68 | 16.51 | 15.93 | 190.8 |
| Alternative 3, milestone 1 | 256 | 256 | 2,020,278 | 0 | 133,382,248 | 13.41 | 32.78 | 30.95 | 190.6 |
| Alternative 3, milestone 1 | max | 383 | 3,022,181 | 0 | 199,552,382 | 20.09 | 48.80 | 45.97 | 190.6 |
| Alternative 4, milestone 1 | 1 | 1 | 8,606 | 0 | 66,878 | 0.14 | 0.23 | 0.75 | 178.7 |
| Alternative 4, milestone 1 | 16 | 16 | 127,290 | 0 | 1,070,048 | 0.60 | 2.12 | 2.67 | 164.2 |
| Alternative 4, milestone 1 | 64 | 64 | 507,066 | 0 | 4,280,120 | 1.98 | 7.83 | 8.66 | 163.4 |
| Alternative 4, milestone 1 | 128 | 128 | 1,013,434 | 0 | 8,560,168 | 3.82 | 15.60 | 16.51 | 163.0 |
| Alternative 4, milestone 1 | 256 | 256 | 2,026,171 | 0 | 17,120,360 | 7.65 | 30.43 | 32.31 | 163.1 |
| Alternative 4, milestone 1 | max | 270 | 2,136,939 | 0 | 18,056,640 | 16.21 | 32.82 | 34.28 | 164.4 |
| Alternative 1, milestone 2 | 1 | 1 | 202,302 | 201,360 | 56,445 | 31.89 | 8.23 | 8.78 | 225.8 |
| Alternative 1, milestone 2 | 16 | 16 | 230,582 | 226,368 | 903,120 | 70.56 | 9.53 | 9.78 | 181.9 |
| Alternative 1, milestone 2 | 64 | 64 | 307,414 | 292,736 | 3,612,408 | 178.81 | 10.95 | 11.06 | 178.6 |
| Alternative 1, milestone 2 | 128 | 128 | 329,906 | 301,276 | 7,224,744 | 313.04 | 12.24 | 12.02 | 178.3 |
| Alternative 1, milestone 2 | 256 | 256 | 369,358 | 312,824 | 14,449,512 | 637.54 | 14.23 | 14.05 | 178.7 |
| Alternative 1, milestone 2 | max | 3,541 | 1,072,402 | 299,736 | 199,866,465 | 8,921.97 | 64.44 | 51.24 | 178.4 |
| Alternative 2, milestone 2 | 1 | 1 | 202,654 | 201,752 | 519,009 | 29.27 | 8.28 | 8.87 | 220.2 |
| Alternative 2, milestone 2 | 16 | 16 | 229,717 | 225,664 | 8,304,144 | 73.56 | 9.42 | 9.77 | 175.5 |
| Alternative 2, milestone 2 | 64 | 64 | 304,982 | 290,848 | 33,216,576 | 184.63 | 11.02 | 11.02 | 173.1 |
| Alternative 2, milestone 2 | 128 | 128 | 328,562 | 300,988 | 66,433,152 | 333.04 | 12.04 | 12.05 | 175.3 |
| Alternative 2, milestone 2 | 256 | 256 | 366,382 | 311,928 | 132,866,304 | 641.68 | 14.57 | 13.71 | 173.2 |
| Alternative 2, milestone 2 | max | 385 | 372,225 | 290,680 | 199,818,465 | 968.14 | 16.66 | 15.41 | 173.7 |
| Alternative 3, milestone 2 | 1 | 1 | 204,062 | 203,192 | 55,666 | 31.74 | 8.29 | 8.83 | 228.2 |
| Alternative 3, milestone 2 | 16 | 16 | 228,214 | 225,152 | 890,656 | 69.85 | 9.33 | 9.71 | 179.5 |
| Alternative 3, milestone 2 | 64 | 64 | 299,350 | 289,280 | 3,562,552 | 177.55 | 10.87 | 11.01 | 176.3 |
| Alternative 3, milestone 2 | 128 | 128 | 320,594 | 301,180 | 7,125,032 | 315.61 | 11.90 | 12.03 | 176.0 |
| Alternative 3, milestone 2 | 256 | 256 | 349,166 | 311,064 | 14,250,088 | 618.59 | 14.25 | 13.88 | 176.9 |
| Alternative 3, milestone 2 | max | 3,591 | 847,102 | 322,088 | 199,891,218 | 9,296.29 | 64.45 | 52.26 | 176.8 |
| Alternative 4, milestone 2 | 1 | 1 | 202,167 | 201,296 | 66,878 | 28.65 | 8.25 | 8.78 | 209.8 |
| Alternative 4, milestone 2 | 16 | 16 | 226,991 | 223,584 | 1,070,048 | 71.49 | 9.26 | 9.67 | 166.6 |
| Alternative 4, milestone 2 | 64 | 64 | 303,039 | 291,520 | 4,280,120 | 179.25 | 10.84 | 10.91 | 164.5 |
| Alternative 4, milestone 2 | 128 | 128 | 323,899 | 301,564 | 8,560,168 | 314.30 | 11.94 | 11.86 | 163.8 |
| Alternative 4, milestone 2 | 256 | 256 | 355,384 | 311,416 | 17,120,360 | 609.50 | 14.37 | 13.54 | 164.8 |
| Alternative 4, milestone 2 | max | 2,989 | 805,678 | 299,832 | 199,893,782 | 7,612.61 | 54.41 | 40.99 | 163.6 |

## Contract call (one storage write)

### The fullest block the builder makes

|  | Fork | Transactions included | The gas limit alone admits (computed) | What stopped the builder | Gas per transaction | Block gas used | Block, bytes | of which signatures beside the transactions | of which aggregate proof | Block, MiB | Block bytes per transaction | Peer form of those transactions, MiB (computed) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline (secp256k1) | Hegota | 2,041 | 2,042 | block gas limit | 97,920 | 99.9% | 378,243 | 0 | 0 | 0.361 | 185 | 0.360 |
| Alternative 1, milestone 1 | Hegota | 378 | 378 | block gas limit | 527,908 | 99.8% | 3,011,087 | 2,925,720 | 0 | 2.872 | 7,964 | 2.911 |
| Alternative 2, milestone 1 | Hegota | 389 | 389 | block gas limit | 513,009 | 99.8% | 3,094,375 | 0 | 0 | 2.951 | 7,953 | 2.950 |
| Alternative 3, milestone 1 | Hegota | 379 | 379 | block gas limit | 527,129 | 99.9% | 2,991,762 | 2,933,460 | 0 | 2.853 | 7,892 | 2.893 |
| Alternative 4, milestone 1 | Hegota | 270 | 2,042 | MAX_BLOCK_WITNESS_BYTES, on the block's claim_witnesses | 97,920 | 13.2% | 2,137,749 | 2,089,800 | 0 | 2.039 | 7,915 | 2.040 |
| Alternative 1, milestone 2 | IStar | 2,040 | 2,042 | block gas limit | 97,920 | 99.9% | 760,524 | 0 | 308,956 | 0.725 | 372 | 15.712 |
| Alternative 2, milestone 2 | IStar | 389 | 389 | block gas limit | 513,009 | 99.8% | 372,120 | 0 | 288,568 | 0.355 | 955 | 2.950 |
| Alternative 3, milestone 2 | IStar | 2,040 | 2,042 | block gas limit | 97,920 | 99.9% | 613,516 | 0 | 308,828 | 0.585 | 300 | 15.572 |
| Alternative 4, milestone 2 | IStar | 2,040 | 2,042 | block gas limit | 97,920 | 99.9% | 661,629 | 0 | 310,044 | 0.631 | 324 | 15.416 |

Signatures beside the transactions are the witnesses a block carries outside its transactions. On Alternative 2
the signature is inside the transaction (7,740 bytes each at milestone 1), so that column is 0 there. The pool
column is the bytes peers exchange for the included transactions; it does not change at milestone 2 because
pooled transactions keep their signatures.

### Times at the fullest block

|  | Transactions | Admission by RPC, µs per transaction | Admission from a peer, µs per transaction | Block construction, ms | Import, sequential path, ms | Import, pipeline, all threads (32), ms | Import, pipeline, one execution thread, ms | Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline (secp256k1) | 2,041 | 59.7 (61.3; 2.9) | 57.3 (59.2; 3.9) | 76.35 (76.95; 0.39) | 69.88 (70.79; 0.42) | 17.66 (18.48; 0.71) | 76.28 (77.12; 0.52) | 30 |
| Alternative 1, milestone 1 | 378 | 192.5 (197.0; 3.3) | 144.5 (148.1; 7.4) | 20.44 (20.60; 0.10) | 48.68 (49.70; 0.43) | 45.31 (45.60; 0.18) | 54.07 (54.75; 0.42) | 30 |
| Alternative 2, milestone 1 | 389 | 171.2 (174.4; 3.1) | 124.9 (128.6; 10.6) | 49.07 (49.22; 0.15) | 43.70 (45.21; 0.68) | 9.46 (9.88; 0.24) | 48.40 (50.10; 0.55) | 30 |
| Alternative 3, milestone 1 | 379 | 190.5 (193.6; 3.8) | 141.8 (145.9; 9.5) | 19.48 (19.72; 0.10) | 48.46 (49.62; 0.45) | 45.31 (47.01; 0.50) | 53.01 (54.03; 0.50) | 30 |
| Alternative 4, milestone 1 | 270 | 164.2 (166.1; 4.6) | 119.6 (122.9; 5.3) | 12.88 (13.04; 0.10) | 32.83 (33.91; 0.45) | 34.02 (34.28; 0.18) | 35.78 (36.44; 0.43) | 30 |
| Alternative 1, milestone 2 | 2,040 | 177.7 (181.5; 6.3) | 127.7 (129.7; 5.8) | 5,148.98 (5,429.31; 88.43) | 42.87 (43.87; 0.55) | 34.78 (35.40; 0.46) | 50.17 (50.96; 0.51) | 30 |
| Alternative 2, milestone 2 | 389 | 173.2 (178.0; 8.1) | 125.7 (128.9; 8.5) | 954.34 (972.68; 9.79) | 16.65 (21.20; 1.38) | 15.11 (15.78; 0.39) | 18.26 (18.66; 0.38) | 30 |
| Alternative 3, milestone 2 | 2,040 | 177.9 (181.1; 5.3) | 126.8 (128.7; 6.3) | 5,138.67 (5,155.17; 9.67) | 41.85 (43.48; 0.61) | 34.10 (35.28; 0.60) | 48.41 (49.42; 0.54) | 30 |
| Alternative 4, milestone 2 | 2,040 | 162.9 (166.9; 4.4) | 117.3 (119.2; 4.6) | 5,112.10 (5,212.65; 37.40) | 41.71 (42.78; 0.47) | 31.46 (32.27; 0.51) | 47.40 (49.99; 1.24) | 30 |

### One transaction

|  | Canonical transaction, bytes | Signature bytes beside it | Submitted by RPC, bytes | Between peers, bytes | Announcement, bytes | Signatures | Gas used | Gas the builder reserves | Block with this one transaction, bytes | Empty block, bytes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline (secp256k1) | 183 | 0 | 183 | 185 | 36 | 1 | 97,920 | 214,742 | 839 | 650 |
| Alternative 1, milestone 1 | 219 | 7,740 | 7,968 | 8,076 | 71 | 1 | 527,910 | 710,517 | 8,654 | 684 |
| Alternative 2, milestone 1 | 7,950 | 0 | 7,950 | 7,953 | 37 | 1 | 513,009 | 610,929 | 8,608 | 650 |
| Alternative 3, milestone 1 | 147 | 7,740 | 7,896 | 8,004 | 71 | 1 | 527,131 | 709,774 | 8,582 | 684 |
| Alternative 4, milestone 1 | 170 | 7,740 | 7,921 | 7,924 | 37 | 1 | 97,920 | 255,666 | 8,609 | 684 |
| Alternative 1, milestone 2 | 219 | 7,740 | 7,968 | 8,076 | 71 | 1 | 97,920 | 245,157 | 203,434 | 717 |
| Alternative 2, milestone 2 | 7,950 | 0 | 7,950 | 7,953 | 37 | 1 | 513,009 | 610,929 | 202,649 | 684 |
| Alternative 3, milestone 2 | 147 | 7,740 | 7,896 | 8,004 | 71 | 1 | 97,920 | 244,414 | 203,362 | 717 |
| Alternative 4, milestone 2 | 170 | 7,740 | 7,921 | 7,924 | 37 | 1 | 97,920 | 255,666 | 202,722 | 684 |

### By block size

|  | Block size asked | Included | Block, bytes | of which aggregate proof | Block gas used | Construction, ms | Import, sequential, ms | Import, pipeline, ms | Admission by RPC, µs per transaction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline (secp256k1) | 1 | 1 | 839 | 0 | 97,920 | 0.15 | 0.15 | 0.62 | 72.1 |
| Baseline (secp256k1) | 16 | 16 | 3,615 | 0 | 1,566,720 | 0.71 | 0.78 | 0.78 | 59.4 |
| Baseline (secp256k1) | 64 | 64 | 12,495 | 0 | 6,266,880 | 2.48 | 2.45 | 1.30 | 59.3 |
| Baseline (secp256k1) | 128 | 128 | 24,335 | 0 | 12,533,760 | 4.79 | 4.80 | 1.81 | 58.8 |
| Baseline (secp256k1) | 256 | 256 | 48,016 | 0 | 25,067,520 | 9.52 | 9.04 | 2.86 | 59.0 |
| Baseline (secp256k1) | max | 2,041 | 378,243 | 0 | 199,854,720 | 76.35 | 69.88 | 17.66 | 59.7 |
| Alternative 1, milestone 1 | 1 | 1 | 8,654 | 0 | 527,910 | 0.17 | 0.24 | 0.70 | 212.5 |
| Alternative 1, milestone 1 | 16 | 16 | 128,117 | 0 | 8,446,560 | 0.99 | 2.32 | 2.60 | 195.9 |
| Alternative 1, milestone 1 | 64 | 64 | 510,390 | 0 | 33,786,168 | 3.53 | 8.48 | 8.35 | 192.9 |
| Alternative 1, milestone 1 | 128 | 128 | 1,020,086 | 0 | 67,572,264 | 6.91 | 16.91 | 15.83 | 192.0 |
| Alternative 1, milestone 1 | 256 | 256 | 2,039,478 | 0 | 135,144,552 | 13.82 | 33.15 | 30.85 | 192.6 |
| Alternative 1, milestone 1 | max | 378 | 3,011,087 | 0 | 199,549,404 | 20.44 | 48.68 | 45.31 | 192.5 |
| Alternative 2, milestone 1 | 1 | 1 | 8,608 | 0 | 513,009 | 0.24 | 0.22 | 0.62 | 189.9 |
| Alternative 2, milestone 1 | 16 | 16 | 127,905 | 0 | 8,208,144 | 2.15 | 2.03 | 1.08 | 172.7 |
| Alternative 2, milestone 1 | 64 | 64 | 509,650 | 0 | 32,832,576 | 8.13 | 7.35 | 2.23 | 171.0 |
| Alternative 2, milestone 1 | 128 | 128 | 1,018,642 | 0 | 65,665,152 | 16.13 | 14.50 | 3.64 | 171.0 |
| Alternative 2, milestone 1 | 256 | 256 | 2,036,626 | 0 | 131,330,304 | 32.24 | 28.54 | 6.48 | 171.0 |
| Alternative 2, milestone 1 | max | 389 | 3,094,375 | 0 | 199,560,501 | 49.07 | 43.70 | 9.46 | 171.2 |
| Alternative 3, milestone 1 | 1 | 1 | 8,582 | 0 | 527,131 | 0.16 | 0.24 | 0.66 | 209.9 |
| Alternative 3, milestone 1 | 16 | 16 | 126,965 | 0 | 8,434,096 | 0.94 | 2.29 | 2.60 | 191.8 |
| Alternative 3, milestone 1 | 64 | 64 | 505,782 | 0 | 33,736,312 | 3.35 | 8.52 | 8.28 | 190.3 |
| Alternative 3, milestone 1 | 128 | 128 | 1,010,870 | 0 | 67,472,552 | 6.61 | 16.81 | 15.77 | 190.4 |
| Alternative 3, milestone 1 | 256 | 256 | 2,021,046 | 0 | 134,945,128 | 13.21 | 32.91 | 30.76 | 190.8 |
| Alternative 3, milestone 1 | max | 379 | 2,991,762 | 0 | 199,782,073 | 19.48 | 48.46 | 45.31 | 190.5 |
| Alternative 4, milestone 1 | 1 | 1 | 8,609 | 0 | 97,920 | 0.14 | 0.23 | 0.74 | 179.7 |
| Alternative 4, milestone 1 | 16 | 16 | 127,338 | 0 | 1,566,720 | 0.60 | 2.16 | 2.67 | 164.8 |
| Alternative 4, milestone 1 | 64 | 64 | 507,258 | 0 | 6,266,880 | 1.98 | 7.88 | 8.61 | 163.6 |
| Alternative 4, milestone 1 | 128 | 128 | 1,013,818 | 0 | 12,533,760 | 3.84 | 15.71 | 16.49 | 163.5 |
| Alternative 4, milestone 1 | 256 | 256 | 2,026,939 | 0 | 25,067,520 | 7.63 | 30.56 | 32.15 | 163.0 |
| Alternative 4, milestone 1 | max | 270 | 2,137,749 | 0 | 26,438,400 | 12.88 | 32.83 | 34.02 | 164.2 |
| Alternative 1, milestone 2 | 1 | 1 | 203,434 | 202,488 | 97,920 | 28.62 | 8.33 | 8.96 | 227.2 |
| Alternative 1, milestone 2 | 16 | 16 | 229,158 | 224,896 | 1,566,720 | 61.23 | 9.42 | 9.82 | 183.9 |
| Alternative 1, milestone 2 | 64 | 64 | 306,006 | 291,136 | 6,266,880 | 161.74 | 10.85 | 11.12 | 181.0 |
| Alternative 1, milestone 2 | 128 | 128 | 329,522 | 300,508 | 12,533,760 | 293.08 | 12.12 | 12.17 | 180.6 |
| Alternative 1, milestone 2 | 256 | 256 | 368,879 | 311,576 | 25,067,520 | 593.83 | 14.49 | 14.04 | 179.6 |
| Alternative 1, milestone 2 | max | 2,040 | 760,524 | 308,956 | 199,756,800 | 5,148.98 | 42.87 | 34.78 | 177.7 |
| Alternative 2, milestone 2 | 1 | 1 | 202,649 | 201,744 | 513,009 | 26.49 | 8.36 | 8.91 | 219.1 |
| Alternative 2, milestone 2 | 16 | 16 | 229,085 | 224,984 | 8,208,144 | 64.67 | 9.38 | 9.86 | 175.9 |
| Alternative 2, milestone 2 | 64 | 64 | 305,526 | 291,200 | 32,832,576 | 178.03 | 10.92 | 11.04 | 173.5 |
| Alternative 2, milestone 2 | 128 | 128 | 328,530 | 300,572 | 65,665,152 | 318.00 | 12.06 | 11.97 | 174.2 |
| Alternative 2, milestone 2 | 256 | 256 | 366,606 | 311,384 | 131,330,304 | 631.83 | 14.58 | 13.60 | 173.0 |
| Alternative 2, milestone 2 | max | 389 | 372,120 | 288,568 | 199,560,501 | 954.34 | 16.65 | 15.11 | 173.2 |
| Alternative 3, milestone 2 | 1 | 1 | 203,362 | 202,488 | 97,920 | 27.36 | 8.29 | 8.86 | 223.2 |
| Alternative 3, milestone 2 | 16 | 16 | 227,494 | 224,384 | 1,566,720 | 62.33 | 9.39 | 9.78 | 179.2 |
| Alternative 3, milestone 2 | 64 | 64 | 300,310 | 290,048 | 6,266,880 | 163.45 | 11.00 | 11.10 | 177.4 |
| Alternative 3, milestone 2 | 128 | 128 | 321,362 | 301,564 | 12,533,760 | 300.85 | 12.20 | 11.97 | 176.8 |
| Alternative 3, milestone 2 | 256 | 256 | 350,671 | 311,800 | 25,067,520 | 591.90 | 14.12 | 13.72 | 178.3 |
| Alternative 3, milestone 2 | max | 2,040 | 613,516 | 308,828 | 199,756,800 | 5,138.67 | 41.85 | 34.10 | 177.9 |
| Alternative 4, milestone 2 | 1 | 1 | 202,722 | 201,848 | 97,920 | 28.82 | 8.39 | 8.95 | 214.1 |
| Alternative 4, milestone 2 | 16 | 16 | 228,927 | 225,472 | 1,566,720 | 66.54 | 9.48 | 9.82 | 167.1 |
| Alternative 4, milestone 2 | 64 | 64 | 303,359 | 291,648 | 6,266,880 | 165.22 | 11.03 | 10.99 | 166.0 |
| Alternative 4, milestone 2 | 128 | 128 | 323,195 | 300,476 | 12,533,760 | 299.00 | 12.10 | 11.90 | 165.0 |
| Alternative 4, milestone 2 | 256 | 256 | 355,576 | 310,840 | 25,067,520 | 606.65 | 14.62 | 13.48 | 165.0 |
| Alternative 4, milestone 2 | max | 2,040 | 661,629 | 310,044 | 199,756,800 | 5,112.10 | 41.71 | 31.46 | 162.9 |

## Two signatures per transaction

### The fullest block the builder makes

|  | Fork | Transactions included | The gas limit alone admits (computed) | What stopped the builder | Gas per transaction | Block gas used | Block, bytes | of which signatures beside the transactions | of which aggregate proof | Block, MiB | Block bytes per transaction | Peer form of those transactions, MiB (computed) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Alternative 1, milestone 1 | Hegota | 195 | 195 | block gas limit | 1,022,561 | 99.7% | 3,082,279 | 3,018,600 | 0 | 2.939 | 15,803 | 2.978 |
| Alternative 2, milestone 1 | Hegota | 196 | 196 | block gas limit | 1,018,940 | 99.9% | 3,095,302 | 0 | 0 | 2.952 | 15,789 | 2.951 |
| Alternative 3, milestone 1 | Hegota | 195 | 196 | block gas limit | 1,019,943 | 99.4% | 3,056,344 | 3,018,600 | 0 | 2.915 | 15,670 | 2.953 |
| Alternative 4, milestone 1 | Hegota | 135 | 1,753 | MAX_BLOCK_WITNESS_BYTES, on the block's claim_witnesses | 114,054 | 7.7% | 2,122,088 | 2,089,800 | 0 | 2.024 | 15,714 | 2.024 |
| Alternative 1, milestone 2 | IStar | 2,176 | 2,177 | block gas limit | 91,841 | 99.9% | 1,013,120 | 0 | 322,600 | 0.966 | 465 | 33.232 |
| Alternative 2, milestone 2 | IStar | 196 | 196 | block gas limit | 1,018,940 | 99.9% | 352,506 | 0 | 290,072 | 0.336 | 1,795 | 2.951 |
| Alternative 3, milestone 2 | IStar | 2,240 | 2,241 | block gas limit | 89,223 | 99.9% | 734,400 | 0 | 321,512 | 0.700 | 328 | 33.923 |
| Alternative 4, milestone 2 | IStar | 1,752 | 1,753 | block gas limit | 114,054 | 99.9% | 698,617 | 0 | 298,456 | 0.666 | 398 | 26.271 |

Signatures beside the transactions are the witnesses a block carries outside its transactions. On Alternative 2
the signature is inside the transaction (7,740 bytes each at milestone 1), so that column is 0 there. The pool
column is the bytes peers exchange for the included transactions; it does not change at milestone 2 because
pooled transactions keep their signatures.

### Times at the fullest block

|  | Transactions | Admission by RPC, µs per transaction | Admission from a peer, µs per transaction | Block construction, ms | Import, sequential path, ms | Import, pipeline, all threads (32), ms | Import, pipeline, one execution thread, ms | Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Alternative 1, milestone 1 | 195 | 348.9 (356.4; 4.2) | 255.5 (260.6; 13.1) | 13.71 (13.81; 0.06) | 44.83 (45.80; 0.37) | 44.81 (45.32; 0.32) | 49.73 (50.26; 0.34) | 30 |
| Alternative 2, milestone 1 | 196 | 326.4 (331.8; 4.5) | 234.2 (239.7; 15.5) | 46.46 (46.61; 0.09) | 41.21 (42.06; 0.49) | 8.41 (8.83; 0.18) | 46.12 (46.34; 0.14) | 30 |
| Alternative 3, milestone 1 | 195 | 348.2 (352.5; 6.7) | 251.9 (256.5; 14.1) | 13.17 (13.23; 0.04) | 44.72 (45.86; 0.47) | 44.57 (45.08; 0.19) | 48.87 (49.39; 0.27) | 30 |
| Alternative 4, milestone 1 | 135 | 309.9 (312.6; 3.0) | 222.0 (224.1; 5.2) | 10.56 (10.65; 0.07) | 30.84 (31.13; 0.15) | 33.07 (33.49; 0.24) | 33.48 (34.12; 0.30) | 30 |
| Alternative 1, milestone 2 | 2,176 | 332.9 (339.0; 7.3) | 235.5 (238.4; 5.8) | 11,130.12 (11,247.29; 46.83) | 45.67 (48.79; 1.12) | 39.14 (40.34; 0.60) | 52.53 (54.14; 0.66) | 30 |
| Alternative 2, milestone 2 | 196 | 330.7 (339.7; 8.6) | 239.1 (247.4; 18.3) | 957.96 (976.95; 8.77) | 14.40 (15.99; 0.63) | 13.78 (14.89; 0.44) | 15.10 (15.74; 0.37) | 30 |
| Alternative 3, milestone 2 | 2,240 | 330.3 (338.7; 7.2) | 234.8 (237.5; 6.3) | 11,382.56 (11,470.34; 35.28) | 45.21 (47.70; 1.04) | 39.08 (40.36; 0.79) | 50.74 (52.18; 0.79) | 30 |
| Alternative 4, milestone 2 | 1,752 | 306.8 (313.9; 5.0) | 217.1 (220.0; 6.3) | 8,866.20 (8,968.65; 41.38) | 37.85 (38.69; 0.44) | 30.25 (31.00; 0.49) | 41.24 (43.41; 1.04) | 30 |

### One transaction

|  | Canonical transaction, bytes | Signature bytes beside it | Submitted by RPC, bytes | Between peers, bytes | Announcement, bytes | Signatures | Gas used | Gas the builder reserves | Block with this one transaction, bytes | Empty block, bytes |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Alternative 1, milestone 1 | 314 | 15,480 | 15,806 | 16,014 | 71 | 2 | 1,022,561 | 1,117,737 | 16,494 | 684 |
| Alternative 2, milestone 1 | 15,786 | 0 | 15,786 | 15,789 | 37 | 2 | 1,018,940 | 1,018,940 | 16,444 | 650 |
| Alternative 3, milestone 1 | 182 | 15,480 | 15,674 | 15,880 | 71 | 2 | 1,019,946 | 1,116,726 | 16,360 | 684 |
| Alternative 4, milestone 1 | 226 | 15,480 | 15,720 | 15,723 | 37 | 2 | 114,054 | 208,510 | 16,408 | 684 |
| Alternative 1, milestone 2 | 314 | 15,480 | 15,806 | 16,014 | 71 | 2 | 91,841 | 187,017 | 215,163 | 717 |
| Alternative 2, milestone 2 | 15,786 | 0 | 15,786 | 15,789 | 37 | 2 | 1,018,940 | 1,018,940 | 216,152 | 684 |
| Alternative 3, milestone 2 | 182 | 15,480 | 15,674 | 15,880 | 71 | 2 | 89,226 | 186,006 | 215,413 | 717 |
| Alternative 4, milestone 2 | 226 | 15,480 | 15,720 | 15,723 | 37 | 2 | 114,054 | 208,510 | 215,530 | 684 |

### By block size

|  | Block size asked | Included | Block, bytes | of which aggregate proof | Block gas used | Construction, ms | Import, sequential, ms | Import, pipeline, ms | Admission by RPC, µs per transaction |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Alternative 1, milestone 1 | 1 | 1 | 16,494 | 0 | 1,022,561 | 0.18 | 0.34 | 0.81 | 367.7 |
| Alternative 1, milestone 1 | 16 | 16 | 253,541 | 0 | 16,360,976 | 1.22 | 3.89 | 4.34 | 351.9 |
| Alternative 1, milestone 1 | 64 | 64 | 1,012,086 | 0 | 65,443,904 | 4.48 | 14.88 | 15.26 | 348.8 |
| Alternative 1, milestone 1 | 128 | 128 | 2,023,478 | 0 | 130,887,808 | 8.94 | 29.53 | 29.63 | 349.1 |
| Alternative 1, milestone 1 | max | 195 | 3,082,279 | 0 | 199,399,395 | 13.71 | 44.83 | 44.81 | 348.9 |
| Alternative 2, milestone 1 | 1 | 1 | 16,444 | 0 | 1,018,940 | 0.35 | 0.31 | 0.61 | 345.6 |
| Alternative 2, milestone 1 | 16 | 16 | 253,281 | 0 | 16,303,040 | 3.91 | 3.69 | 1.49 | 328.9 |
| Alternative 2, milestone 1 | 64 | 64 | 1,011,154 | 0 | 65,212,160 | 15.21 | 13.61 | 3.39 | 327.6 |
| Alternative 2, milestone 1 | 128 | 128 | 2,021,650 | 0 | 130,424,320 | 30.35 | 27.09 | 5.91 | 328.7 |
| Alternative 2, milestone 1 | max | 196 | 3,095,302 | 0 | 199,712,240 | 46.46 | 41.21 | 8.41 | 326.4 |
| Alternative 3, milestone 1 | 1 | 1 | 16,360 | 0 | 1,019,946 | 0.18 | 0.34 | 0.76 | 364.9 |
| Alternative 3, milestone 1 | 16 | 16 | 251,413 | 0 | 16,319,124 | 1.17 | 3.92 | 4.30 | 349.0 |
| Alternative 3, milestone 1 | 64 | 64 | 1,003,574 | 0 | 65,276,388 | 4.33 | 14.89 | 15.21 | 347.2 |
| Alternative 3, milestone 1 | 128 | 128 | 2,006,454 | 0 | 130,552,716 | 8.59 | 29.70 | 29.58 | 346.6 |
| Alternative 3, milestone 1 | max | 195 | 3,056,344 | 0 | 198,888,942 | 13.17 | 44.72 | 44.57 | 348.2 |
| Alternative 4, milestone 1 | 1 | 1 | 16,408 | 0 | 114,054 | 0.15 | 0.34 | 0.78 | 326.7 |
| Alternative 4, milestone 1 | 16 | 16 | 252,122 | 0 | 1,824,864 | 0.78 | 3.85 | 4.50 | 310.6 |
| Alternative 4, milestone 1 | 64 | 64 | 1,006,394 | 0 | 7,299,456 | 2.70 | 14.61 | 15.91 | 308.2 |
| Alternative 4, milestone 1 | 128 | 128 | 2,012,090 | 0 | 14,598,912 | 5.35 | 28.89 | 31.16 | 308.8 |
| Alternative 4, milestone 1 | max | 135 | 2,122,088 | 0 | 15,397,290 | 10.56 | 30.84 | 33.07 | 309.9 |
| Alternative 1, milestone 2 | 1 | 1 | 215,163 | 214,120 | 91,841 | 30.57 | 8.37 | 8.95 | 391.3 |
| Alternative 1, milestone 2 | 16 | 16 | 276,966 | 271,168 | 1,469,456 | 91.00 | 9.52 | 9.96 | 338.6 |
| Alternative 1, milestone 2 | 64 | 64 | 321,938 | 300,924 | 5,877,824 | 294.53 | 11.10 | 11.57 | 339.7 |
| Alternative 1, milestone 2 | 128 | 128 | 353,390 | 312,088 | 11,755,648 | 594.06 | 12.31 | 12.60 | 336.7 |
| Alternative 1, milestone 2 | 256 | 256 | 404,384 | 322,504 | 23,511,296 | 1,220.94 | 14.77 | 14.66 | 338.1 |
| Alternative 1, milestone 2 | max | 2,176 | 1,013,120 | 322,600 | 199,846,016 | 11,130.12 | 45.67 | 39.14 | 332.9 |
| Alternative 2, milestone 2 | 1 | 1 | 216,152 | 215,144 | 1,018,940 | 29.69 | 8.36 | 8.96 | 382.1 |
| Alternative 2, milestone 2 | 16 | 16 | 277,669 | 271,936 | 16,303,040 | 105.35 | 9.53 | 9.90 | 335.4 |
| Alternative 2, milestone 2 | 64 | 64 | 321,714 | 300,860 | 65,212,160 | 321.03 | 11.29 | 11.61 | 334.3 |
| Alternative 2, milestone 2 | 128 | 128 | 353,838 | 312,824 | 130,424,320 | 633.77 | 12.46 | 12.60 | 330.9 |
| Alternative 2, milestone 2 | max | 196 | 352,506 | 290,072 | 199,712,240 | 957.96 | 14.40 | 13.78 | 330.7 |
| Alternative 3, milestone 2 | 1 | 1 | 215,413 | 214,504 | 89,226 | 29.34 | 8.31 | 8.90 | 383.2 |
| Alternative 3, milestone 2 | 16 | 16 | 274,870 | 271,200 | 1,427,604 | 92.47 | 9.58 | 9.92 | 335.3 |
| Alternative 3, milestone 2 | 64 | 64 | 314,834 | 302,332 | 5,710,308 | 301.44 | 11.11 | 11.52 | 336.4 |
| Alternative 3, milestone 2 | 128 | 128 | 335,374 | 311,096 | 11,420,556 | 587.79 | 12.25 | 12.59 | 337.2 |
| Alternative 3, milestone 2 | 256 | 256 | 371,583 | 323,752 | 22,841,160 | 1,255.05 | 14.76 | 14.40 | 334.9 |
| Alternative 3, milestone 2 | max | 2,240 | 734,400 | 321,512 | 199,859,592 | 11,382.56 | 45.21 | 39.08 | 330.3 |
| Alternative 4, milestone 2 | 1 | 1 | 215,530 | 214,600 | 114,054 | 31.08 | 8.41 | 8.87 | 363.6 |
| Alternative 4, milestone 2 | 16 | 16 | 275,359 | 271,008 | 1,824,864 | 88.96 | 9.64 | 9.93 | 311.9 |
| Alternative 4, milestone 2 | 64 | 64 | 317,307 | 302,012 | 7,299,456 | 298.67 | 11.27 | 11.42 | 310.8 |
| Alternative 4, milestone 2 | 128 | 128 | 340,791 | 310,904 | 14,598,912 | 585.74 | 12.56 | 12.43 | 310.4 |
| Alternative 4, milestone 2 | 256 | 256 | 383,528 | 324,456 | 29,197,824 | 1,230.71 | 14.59 | 14.11 | 308.2 |
| Alternative 4, milestone 2 | max | 1,752 | 698,617 | 298,456 | 199,822,608 | 8,866.20 | 37.85 | 30.25 | 306.8 |

## Milestone 1 beside milestone 2 (transfer, the fullest block)

|  | Transactions in the block | Gas per transaction | Block gas used | Block size | Block bytes per transaction | Construction, ms | Import, sequential, ms | Import, pipeline, ms | Admission by RPC, µs |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Alternative 1 | 383 -> 3,541 (9.25x) | 521,803 -> 56,444 | 99.9% -> 99.9% | 2.91 -> 1.02 MiB (0.35x) | 7,961 -> 303 | 21.0 -> 8,922.0 | 49.2 -> 64.4 | 46.2 -> 51.2 | 193.4 -> 178.4 |
| Alternative 2 | 385 -> 385 (1.00x) | 519,009 -> 519,009 | 99.9% -> 99.9% | 2.92 -> 0.35 MiB (0.12x) | 7,950 -> 965 | 48.5 -> 968.1 | 42.6 -> 16.7 | 9.5 -> 15.4 | 171.7 -> 173.7 |
| Alternative 3 | 383 -> 3,591 (9.38x) | 521,024 -> 55,664 | 99.8% -> 99.9% | 2.88 -> 0.81 MiB (0.28x) | 7,889 -> 236 | 20.1 -> 9,296.3 | 48.8 -> 64.5 | 46.0 -> 52.3 | 190.6 -> 176.8 |
| Alternative 4 | 270 -> 2,989 (11.07x) | 66,876 -> 66,876 | 9.0% -> 99.9% | 2.04 -> 0.77 MiB (0.38x) | 7,912 -> 269 | 16.2 -> 7,612.6 | 32.8 -> 54.4 | 34.3 -> 41.0 | 164.4 -> 163.6 |

## Block sizes that do not fit

A fixed size the block cannot hold is recorded, not measured; the fullest block is the `max` row.

- Alternative 1, milestone 1, `two_claims`, 256 transactions asked: the builder includes 195
- Alternative 2, milestone 1, `two_claims`, 256 transactions asked: the builder includes 196
- Alternative 2, milestone 2, `two_claims`, 256 transactions asked: the builder includes 196
- Alternative 3, milestone 1, `two_claims`, 256 transactions asked: the builder includes 195
- Alternative 4, milestone 1, `two_claims`, 256 transactions asked: the builder includes 135

## Verification micro-benchmark

|  | Scheme | Signature, bytes | One verification, us (median) | p95 | sd | Samples | Batches |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline (secp256k1) | secp256k1 | 65 | 21.1 | 21.8 | 3.7 | 1000 | 256 on 1 thread(s): 5.47 ms; 256 on 32 thread(s): 0.57 ms |
| A1 M1 | leanSPHINCS | 7740 | 95.5 | 98.3 | 7.9 | 1000 | 256 on 1 thread(s): 26.07 ms; 256 on 32 thread(s): 1.26 ms |
| A2 M1 | leanSPHINCS | 7740 | 98.1 | 98.5 | 10.2 | 1000 | 256 on 1 thread(s): 26.59 ms; 256 on 32 thread(s): 1.27 ms |
| A3 M1 | leanSPHINCS | 7740 | 98.1 | 98.7 | 8.1 | 1000 | 256 on 1 thread(s): 26.15 ms; 256 on 32 thread(s): 1.26 ms |
| A4 M1 | leanSPHINCS | 7740 | 94.6 | 97.5 | 5.7 | 1000 | 256 on 1 thread(s): 25.93 ms; 256 on 32 thread(s): 1.27 ms |
| A1 M2 | leanSPHINCS | 7740 | 95.0 | 98.0 | 5.6 | 1000 | 256 on 1 thread(s): 26.65 ms; 256 on 32 thread(s): 1.27 ms |
| A2 M2 | leanSPHINCS | 7740 | 94.8 | 97.9 | 4.2 | 1000 | 256 on 1 thread(s): 26.49 ms; 256 on 32 thread(s): 1.27 ms |
| A3 M2 | leanSPHINCS | 7740 | 97.8 | 98.6 | 9.1 | 1000 | 256 on 1 thread(s): 25.47 ms; 256 on 32 thread(s): 1.27 ms |
| A4 M2 | leanSPHINCS | 7740 | 101.6 | 101.8 | 7.7 | 1000 | 256 on 1 thread(s): 25.66 ms; 256 on 32 thread(s): 1.26 ms |

## Standalone aggregation benchmark (the prover alone)

The measurement host. Proving a batch of n leanSPHINCS signatures as a tree of leaves and nodes, then verifying
the proof; `Native verify` is verifying the n signatures one by one on one thread.

### Batch size (leaves of 512 signatures, fan-in 16, rate 1/2, all threads)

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

### Leaf size at 2,048 signatures

| Leaf size | Proving, median s | p95 s | sd / mean | Signatures / s | Proof, bytes | Proof / raw signatures | Verify, median ms | Native verify, median ms | Verify / native | Peak memory, GiB |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 128 | 6.098 | 6.117 | 0.2% | 336 | 311,304 | 0.020 | 11.08 | 192.59 | 0.058 | 3.56 |
| 256 | 5.455 | 5.463 | 0.1% | 375 | 308,600 | 0.019 | 10.72 | 195.01 | 0.055 | 3.13 |
| 512 | 5.292 | 5.331 | 0.4% | 387 | 308,564 | 0.019 | 10.47 | 196.00 | 0.053 | 4.16 |
| 1,024 | 5.255 | 5.268 | 0.2% | 390 | 299,328 | 0.019 | 10.06 | 193.37 | 0.052 | 7.68 |
| 2,048 | 5.653 | 5.747 | 1.2% | 362 | 359,876 | 0.023 | 10.60 | 198.89 | 0.053 | 21.31 |

### Code rate at 512 signatures (log of the inverse rate)

| Rate | Proving, median s | p95 s | sd / mean | Signatures / s | Proof, bytes | Proof / raw signatures | Verify, median ms | Native verify, median ms | Verify / native | Peak memory, GiB |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1/2 | 1.224 | 1.232 | 0.3% | 418 | 323,368 | 0.082 | 9.54 | 48.51 | 0.197 | 4.09 |
| 1/4 | 1.506 | 1.518 | 0.4% | 340 | 228,276 | 0.058 | 7.26 | 49.26 | 0.147 | 4.10 |
| 1/8 | 2.103 | 2.117 | 0.3% | 243 | 191,632 | 0.048 | 6.36 | 48.58 | 0.131 | 5.24 |
| 1/16 | 3.310 | 3.318 | 0.1% | 155 | 172,660 | 0.044 | 5.95 | 49.20 | 0.121 | 8.86 |

### Prover threads at 512 signatures

| Threads | Proving, median s | p95 s | sd / mean | Signatures / s | Proof, bytes | Proof / raw signatures | Verify, median ms | Native verify, median ms | Verify / native | Peak memory, GiB |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 4.716 | 4.730 | 0.2% | 109 | 323,368 | 0.082 | 9.45 | 48.59 | 0.194 | 3.54 |
| 2 | 2.760 | 2.766 | 0.1% | 186 | 323,368 | 0.082 | 9.41 | 48.51 | 0.194 | 3.81 |
| 4 | 1.912 | 1.927 | 0.4% | 268 | 323,368 | 0.082 | 9.44 | 48.62 | 0.194 | 3.94 |
| 8 | 1.577 | 1.585 | 0.5% | 325 | 323,368 | 0.082 | 9.47 | 48.26 | 0.196 | 4.02 |
| 16 | 1.232 | 1.238 | 0.3% | 416 | 323,368 | 0.082 | 9.46 | 48.54 | 0.195 | 4.09 |
| default | 1.224 | 1.232 | 0.3% | 418 | 323,368 | 0.082 | 9.54 | 48.51 | 0.197 | 4.09 |

### 4,096 signatures, leaves at rate 1/2 and nodes at rate 1/8

| Rates | Proving, median s | p95 s | sd / mean | Signatures / s | Proof, bytes | Proof / raw signatures | Verify, median ms | Native verify, median ms | Verify / native | Peak memory, GiB |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1/2, 1/8 | 11.237 | 11.259 | 0.1% | 365 | 188,032 | 0.006 | 7.89 | 387.68 | 0.020 | 4.16 |

### The second host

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

## Lines of code

Lines added / deleted, attributed to a component by file and, in two files that mix responsibilities, by
enclosing function (`scripts/complexity.py`). Milestone 1 is counted against the commit that bumps the Rust
toolchain (a prerequisite common to the four); milestone 2 against the milestone-1 tree, with the measurement
harness excluded and the commit that adds the IStar fork subtracted.

#### Milestone 1: lines added / deleted

| Component | Alternative 1 | Alternative 2 | Alternative 3 | Alternative 4 |
|---|---:|---:|---:|---:|
| Block construction | +99 / -7 |  | +99 / -7 | +155 / -7 |
| Block format and commitments | +226 / -1 |  | +225 / -1 | +215 / -1 |
| Block validation | +231 / -0 |  | +231 / -0 | +476 / -0 |
| Cryptographic integration | +47 / -0 | +47 / -0 | +47 / -0 | +47 / -0 |
| EVM, opcodes and precompiles | +62 / -4 | +678 / -329 | +40 / -7 | +331 / -337 |
| Engine API | +66 / -7 |  | +66 / -7 | +67 / -7 |
| Mempool | +393 / -38 | +15 / -19 | +393 / -38 | +344 / -64 |
| Other (CLI and node wiring) | +15 / -1 | +1 / -1 | +15 / -1 |  |
| Other (blockchain.rs) | +59 / -2 | +2 / -2 | +59 / -2 | +88 / -0 |
| Other (error types) | +14 / -0 | +9 / -5 | +14 / -0 | +32 / -5 |
| Other (metrics) | +147 / -0 |  | +147 / -0 | +126 / -0 |
| Other (stateless guest) | +29 / -1 |  | +29 / -1 | +47 / -2 |
| P2P networking | +832 / -32 |  | +832 / -32 | +112 / -8 |
| RPC (submission and queries) | +35 / -1 |  | +35 / -1 | +49 / -18 |
| Transaction types and serialization | +302 / -14 | +182 / -178 | +319 / -23 | +481 / -232 |
| Transaction validation | +77 / -3 | +57 / -54 | +38 / -0 | +90 / -36 |
| **Production code, total** | **+2,634 / -111** | **+991 / -588** | **+2,589 / -120** | **+2,660 / -717** |
| Tests | +2,500 / -1 | +2,059 / -1,101 | +2,569 / -23 | +5,408 / -1,266 |
| Documentation | +383 / -0 | +110 / -101 | +402 / -0 | +1,150 / -116 |
| Tooling | +575 / -0 | +8 / -35 | +554 / -0 | +569 / -30 |
| Generated or lock | +110 / -0 | +39 / -0 | +110 / -0 | +59 / -2 |
| Build configuration | +9 / -1 | +13 / -1 | +9 / -1 | +15 / -1 |

#### Milestone 2: lines added / deleted over the milestone-1 tree

| Component | Alternative 1 | Alternative 2 | Alternative 3 | Alternative 4 |
|---|---:|---:|---:|---:|
| Block construction | +167 / -21 | +103 / -6 | +167 / -21 | +229 / -38 |
| Block format and commitments | +253 / -7 | +168 / -1 | +253 / -7 | +80 / -14 |
| Block validation | +156 / -3 | +182 / -2 | +157 / -3 | +165 / -22 |
| Cryptographic integration | +150 / -0 | +150 / -0 | +150 / -0 | +150 / -0 |
| EVM, opcodes and precompiles | +61 / -21 | +36 / -4 | +61 / -21 |  |
| Engine API | +105 / -16 | +38 / -2 | +105 / -16 |  |
| Mempool | +18 / -8 | +36 / -0 | +18 / -8 |  |
| Other (blockchain.rs) | +1 / -0 | +13 / -0 | +1 / -0 |  |
| Other (error types) | +10 / -0 | +16 / -0 | +10 / -0 | +4 / -0 |
| Other (stateless guest) | +1 / -0 | +48 / -4 | +1 / -0 |  |
| RPC (submission and queries) | +43 / -5 | +17 / -2 | +43 / -5 | +2 / -1 |
| Transaction types and serialization | +45 / -4 | +320 / -30 | +47 / -4 | +75 / -5 |
| Transaction validation | +58 / -12 | +3 / -0 | +56 / -12 |  |
| **Production code, total** | **+1,068 / -97** | **+1,130 / -51** | **+1,069 / -97** | **+705 / -80** |
| Tests | +2,632 / -0 | +3,615 / -0 | +2,671 / -0 | +3,057 / -15 |
| Documentation | +131 / -9 | +211 / -1 | +138 / -12 | +266 / -6 |
| Tooling | +7 / -0 | +5 / -0 | +7 / -0 | +4 / -2 |
| Generated or lock | +402 / -0 | +402 / -0 | +402 / -0 | +402 / -0 |
| Build configuration | +6 / -1 | +6 / -1 | +6 / -1 | +12 / -4 |

#### Totals of production code, and the IStar fork commit apart

|  | Milestone 1 | Milestone 2 | Added, both milestones | IStar fork commit, production | IStar fork commit, tests |
|---|---:|---:|---:|---:|---:|
| Alternative 1 | +2,634 / -111 | +1,068 / -97 | 3,702 | +22 / -4 | +162 / -1 |
| Alternative 2 | +991 / -588 | +1,130 / -51 | 2,121 | +23 / -4 | +162 / -0 |
| Alternative 3 | +2,589 / -120 | +1,069 / -97 | 3,658 | +22 / -4 | +162 / -1 |
| Alternative 4 | +2,660 / -717 | +705 / -80 | 3,365 | +24 / -4 | +198 / -0 |

## Execution-spec regression runs

The blockchain fixtures ethrex's runner ships (`tests@v21.0.0` and `tests-bogota-devnet@v2.0.0`), one test per
fixture file. The baseline passes all of them.

### Baseline (secp256k1) (commit c9d292a49): 18808 pass, 0 fail
| Fixtures | Files | Pass | Fail | First error of the failing files |
|---|---:|---:|---:|---|
| for_amsterdamtobogotaattime15k | 44 | 44 | 0 |  |
| for_bogota | 3428 | 3428 | 0 |  |
| every earlier fork and transition | 15336 | 15336 | 0 | |

### Alternative 1, milestone 1 (commit 897a4fc9e): 15345 pass, 3463 fail
| Fixtures | Files | Pass | Fail | First error of the failing files |
|---|---:|---:|---:|---|
| for_amsterdamtobogotaattime15k | 44 | 9 | 35 | the fixture's header lacks the proposal's commitment: 35 |
| for_bogota | 3428 | 0 | 3428 | genesis header differs: the proposal adds a header field: 3428 |
| every earlier fork and transition | 15336 | 15336 | 0 | |

### Alternative 2, milestone 1 (commit f9256461a): 17700 pass, 1108 fail
| Fixtures | Files | Pass | Fail | First error of the failing files |
|---|---:|---:|---:|---|
| for_amsterdamtobogotaattime15k | 44 | 36 | 8 | transactions root: the frame transaction's encoding differs: 7; gas used differs: 1 |
| for_bogota | 3428 | 2328 | 1100 | transactions root: the frame transaction's encoding differs: 1060; the fixture expects another rejection reason for an invalid frame transaction: 38; gas used differs: 2 |
| every earlier fork and transition | 15336 | 15336 | 0 | |

### Alternative 3, milestone 1 (commit 24d7d20cf): 15345 pass, 3463 fail
| Fixtures | Files | Pass | Fail | First error of the failing files |
|---|---:|---:|---:|---|
| for_amsterdamtobogotaattime15k | 44 | 9 | 35 | the fixture's header lacks the proposal's commitment: 35 |
| for_bogota | 3428 | 0 | 3428 | genesis header differs: the proposal adds a header field: 3428 |
| every earlier fork and transition | 15336 | 15336 | 0 | |

### Alternative 4, milestone 1 (commit cec632319): 15345 pass, 3463 fail
| Fixtures | Files | Pass | Fail | First error of the failing files |
|---|---:|---:|---:|---|
| for_amsterdamtobogotaattime15k | 44 | 9 | 35 | the fixture's header lacks the proposal's commitment: 35 |
| for_bogota | 3428 | 0 | 3428 | genesis header differs: the proposal adds a header field: 3428 |
| every earlier fork and transition | 15336 | 15336 | 0 | |

### Alternative 1, milestone 2 (commit e9ace61cb): 15345 pass, 3463 fail
| Fixtures | Files | Pass | Fail | First error of the failing files |
|---|---:|---:|---:|---|
| for_amsterdamtobogotaattime15k | 44 | 9 | 35 | the fixture's header lacks the proposal's commitment: 35 |
| for_bogota | 3428 | 0 | 3428 | genesis header differs: the proposal adds a header field: 3428 |
| every earlier fork and transition | 15336 | 15336 | 0 | |

### Alternative 2, milestone 2 (commit 3aeb032df): 17700 pass, 1108 fail
| Fixtures | Files | Pass | Fail | First error of the failing files |
|---|---:|---:|---:|---|
| for_amsterdamtobogotaattime15k | 44 | 36 | 8 | transactions root: the frame transaction's encoding differs: 7; gas used differs: 1 |
| for_bogota | 3428 | 2328 | 1100 | transactions root: the frame transaction's encoding differs: 1060; the fixture expects another rejection reason for an invalid frame transaction: 38; gas used differs: 2 |
| every earlier fork and transition | 15336 | 15336 | 0 | |

### Alternative 3, milestone 2 (commit 44d698aa4): 15345 pass, 3463 fail
| Fixtures | Files | Pass | Fail | First error of the failing files |
|---|---:|---:|---:|---|
| for_amsterdamtobogotaattime15k | 44 | 9 | 35 | the fixture's header lacks the proposal's commitment: 35 |
| for_bogota | 3428 | 0 | 3428 | genesis header differs: the proposal adds a header field: 3428 |
| every earlier fork and transition | 15336 | 15336 | 0 | |

### Alternative 4, milestone 2 (commit 3b21a4d25): 15345 pass, 3463 fail
| Fixtures | Files | Pass | Fail | First error of the failing files |
|---|---:|---:|---:|---|
| for_amsterdamtobogotaattime15k | 44 | 9 | 35 | the fixture's header lacks the proposal's commitment: 35 |
| for_bogota | 3428 | 0 | 3428 | genesis header differs: the proposal adds a header field: 3428 |
| every earlier fork and transition | 15336 | 15336 | 0 | |
