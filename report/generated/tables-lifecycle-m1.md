#### Workload: transfer

One transaction:

|  | Canonical transaction, bytes | Signature bytes beside it | Submitted, bytes | Between peers, bytes | Signatures | Gas used | Gas reserved by the builder |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 180 | 0 | 180 | 182 | 1 | 26,038 | 122,822 |
| Alternative 1 | 216 | 7,740 | 7,965 | 8,073 | 1 | 521,805 | 618,597 |
| Alternative 2 | 7,947 | 0 | 7,947 | 7,950 | 1 | 519,009 | 519,009 |
| Alternative 3 | 144 | 7,740 | 7,893 | 8,001 | 1 | 521,026 | 617,854 |
| Alternative 4 | 167 | 7,740 | 7,918 | 7,921 | 1 | 66,878 | 163,746 |

The fullest block at a gas limit of 200,000,000:

|  | Transactions included | The gas limit alone admits (computed) | What stopped the builder | Block gas used | Block, bytes | of which aggregate proof | Block, MiB | Block bytes per transaction | Peer form of those transactions, MiB (computed) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 7,677 | 7,681 | block gas limit | 99.9% | 1,397,872 | 0 | 1.333 | 182 | 1.332 |
| Alternative 1 | 383 | 383 | block gas limit | 99.9% | 3,049,758 | 0 | 2.908 | 7,961 | 2.949 |
| Alternative 2 | 385 | 385 | block gas limit | 99.9% | 3,061,408 | 0 | 2.920 | 7,950 | 2.919 |
| Alternative 3 | 383 | 383 | block gas limit | 99.8% | 3,022,181 | 0 | 2.882 | 7,889 | 2.922 |
| Alternative 4 | 270 | 2,990 | MAX_BLOCK_WITNESS_BYTES, on the block's claim_witnesses | 9.0% | 2,136,939 | 0 | 2.038 | 7,912 | 2.040 |

Times, as median (95th percentile; standard deviation):

|  | Transactions | Admission by RPC, µs per transaction | Admission from a peer, µs per transaction | Block construction, ms | Import, sequential path, ms | Import, pipeline, all threads, ms | Import, pipeline, one execution thread, ms | Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 256 | 59.2 (61.4; 3.9) | 56.7 (59.0; 5.6) | 9.54 (9.62; 0.11) | 8.83 (9.99; 0.48) | 3.01 (3.15; 0.09) | 9.72 (10.07; 0.34) | 30 |
| Baseline | 7,677 | 60.8 (62.5; 5.4) | 57.9 (59.5; 5.7) | 318.15 (320.23; 2.42) | 270.96 (272.83; 1.30) | 65.95 (68.52; 1.41) | 271.79 (274.22; 1.00) | 30 |
| Alternative 1 | 256 | 192.8 (197.2; 5.0) | 144.4 (148.1; 11.6) | 13.89 (14.26; 0.18) | 33.23 (33.88; 0.35) | 30.98 (31.66; 0.24) | 36.75 (37.24; 0.22) | 30 |
| Alternative 1 | 383 | 193.4 (197.7; 4.1) | 144.9 (149.0; 11.8) | 20.98 (21.07; 0.10) | 49.21 (50.34; 0.48) | 46.23 (46.65; 0.22) | 54.32 (54.98; 0.37) | 30 |
| Alternative 2 | 256 | 171.2 (176.1; 7.4) | 124.1 (128.0; 8.5) | 32.28 (32.43; 0.12) | 28.35 (29.25; 0.36) | 6.69 (7.22; 0.30) | 31.92 (32.21; 0.24) | 30 |
| Alternative 2 | 385 | 171.7 (175.2; 3.7) | 124.4 (129.0; 9.0) | 48.53 (48.93; 0.17) | 42.62 (45.18; 0.82) | 9.51 (9.91; 0.20) | 47.58 (48.63; 0.45) | 30 |
| Alternative 3 | 256 | 190.6 (197.1; 6.7) | 141.8 (146.5; 12.4) | 13.41 (13.96; 0.17) | 32.78 (33.84; 0.57) | 30.95 (31.87; 0.34) | 35.80 (36.21; 0.19) | 30 |
| Alternative 3 | 383 | 190.6 (193.5; 5.7) | 142.1 (146.5; 8.7) | 20.09 (20.29; 0.10) | 48.80 (49.94; 0.38) | 45.97 (46.83; 0.38) | 53.28 (54.10; 0.32) | 30 |
| Alternative 4 | 256 | 163.1 (166.3; 2.6) | 119.0 (123.0; 9.1) | 7.65 (8.04; 0.17) | 30.43 (31.19; 0.25) | 32.31 (32.94; 0.52) | 33.79 (34.05; 0.25) | 30 |
| Alternative 4 | 270 | 164.4 (166.4; 3.7) | 119.9 (121.5; 4.9) | 16.21 (16.50; 0.19) | 32.82 (33.54; 0.39) | 34.28 (35.12; 0.29) | 35.23 (36.53; 0.44) | 30 |

#### Workload: contract call

One transaction:

|  | Canonical transaction, bytes | Signature bytes beside it | Submitted, bytes | Between peers, bytes | Signatures | Gas used | Gas reserved by the builder |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 183 | 0 | 183 | 185 | 1 | 97,920 | 214,742 |
| Alternative 1 | 219 | 7,740 | 7,968 | 8,076 | 1 | 527,910 | 710,517 |
| Alternative 2 | 7,950 | 0 | 7,950 | 7,953 | 1 | 513,009 | 610,929 |
| Alternative 3 | 147 | 7,740 | 7,896 | 8,004 | 1 | 527,131 | 709,774 |
| Alternative 4 | 170 | 7,740 | 7,921 | 7,924 | 1 | 97,920 | 255,666 |

The fullest block at a gas limit of 200,000,000:

|  | Transactions included | The gas limit alone admits (computed) | What stopped the builder | Block gas used | Block, bytes | of which aggregate proof | Block, MiB | Block bytes per transaction | Peer form of those transactions, MiB (computed) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 2,041 | 2,042 | block gas limit | 99.9% | 378,243 | 0 | 0.361 | 185 | 0.360 |
| Alternative 1 | 378 | 378 | block gas limit | 99.8% | 3,011,087 | 0 | 2.872 | 7,964 | 2.911 |
| Alternative 2 | 389 | 389 | block gas limit | 99.8% | 3,094,375 | 0 | 2.951 | 7,953 | 2.950 |
| Alternative 3 | 379 | 379 | block gas limit | 99.9% | 2,991,762 | 0 | 2.853 | 7,892 | 2.893 |
| Alternative 4 | 270 | 2,042 | MAX_BLOCK_WITNESS_BYTES, on the block's claim_witnesses | 13.2% | 2,137,749 | 0 | 2.039 | 7,915 | 2.040 |

Times, as median (95th percentile; standard deviation):

|  | Transactions | Admission by RPC, µs per transaction | Admission from a peer, µs per transaction | Block construction, ms | Import, sequential path, ms | Import, pipeline, all threads, ms | Import, pipeline, one execution thread, ms | Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 256 | 59.0 (61.5; 4.9) | 56.7 (59.3; 5.7) | 9.52 (9.60; 0.16) | 9.04 (9.94; 0.34) | 2.86 (3.05; 0.09) | 9.51 (9.83; 0.22) | 30 |
| Baseline | 2,041 | 59.7 (61.3; 2.9) | 57.3 (59.2; 3.9) | 76.35 (76.95; 0.39) | 69.88 (70.79; 0.42) | 17.66 (18.48; 0.71) | 76.28 (77.12; 0.52) | 30 |
| Alternative 1 | 256 | 192.6 (197.7; 6.5) | 144.4 (147.9; 7.3) | 13.82 (13.98; 0.07) | 33.15 (34.06; 0.41) | 30.85 (31.25; 0.17) | 37.10 (37.60; 0.34) | 30 |
| Alternative 1 | 378 | 192.5 (197.0; 3.3) | 144.5 (148.1; 7.4) | 20.44 (20.60; 0.10) | 48.68 (49.70; 0.43) | 45.31 (45.60; 0.18) | 54.07 (54.75; 0.42) | 30 |
| Alternative 2 | 256 | 171.0 (175.3; 8.0) | 124.2 (129.1; 11.8) | 32.24 (32.39; 0.09) | 28.54 (29.49; 0.40) | 6.48 (6.75; 0.16) | 32.06 (33.08; 0.42) | 30 |
| Alternative 2 | 389 | 171.2 (174.4; 3.1) | 124.9 (128.6; 10.6) | 49.07 (49.22; 0.15) | 43.70 (45.21; 0.68) | 9.46 (9.88; 0.24) | 48.40 (50.10; 0.55) | 30 |
| Alternative 3 | 256 | 190.8 (194.3; 6.6) | 141.7 (146.2; 7.8) | 13.21 (13.32; 0.06) | 32.91 (34.15; 0.48) | 30.76 (31.16; 0.32) | 35.98 (36.61; 0.34) | 30 |
| Alternative 3 | 379 | 190.5 (193.6; 3.8) | 141.8 (145.9; 9.5) | 19.48 (19.72; 0.10) | 48.46 (49.62; 0.45) | 45.31 (47.01; 0.50) | 53.01 (54.03; 0.50) | 30 |
| Alternative 4 | 256 | 163.0 (166.5; 5.5) | 118.9 (122.1; 7.1) | 7.63 (7.72; 0.03) | 30.56 (31.31; 0.31) | 32.15 (32.63; 0.23) | 33.80 (34.26; 0.40) | 30 |
| Alternative 4 | 270 | 164.2 (166.1; 4.6) | 119.6 (122.9; 5.3) | 12.88 (13.04; 0.10) | 32.83 (33.91; 0.45) | 34.02 (34.28; 0.18) | 35.78 (36.44; 0.43) | 30 |

#### Workload: two signatures

One transaction:

|  | Canonical transaction, bytes | Signature bytes beside it | Submitted, bytes | Between peers, bytes | Signatures | Gas used | Gas reserved by the builder |
|---|---:|---:|---:|---:|---:|---:|---:|
| Alternative 1 | 314 | 15,480 | 15,806 | 16,014 | 2 | 1,022,561 | 1,117,737 |
| Alternative 2 | 15,786 | 0 | 15,786 | 15,789 | 2 | 1,018,940 | 1,018,940 |
| Alternative 3 | 182 | 15,480 | 15,674 | 15,880 | 2 | 1,019,946 | 1,116,726 |
| Alternative 4 | 226 | 15,480 | 15,720 | 15,723 | 2 | 114,054 | 208,510 |

The fullest block at a gas limit of 200,000,000:

|  | Transactions included | The gas limit alone admits (computed) | What stopped the builder | Block gas used | Block, bytes | of which aggregate proof | Block, MiB | Block bytes per transaction | Peer form of those transactions, MiB (computed) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Alternative 1 | 195 | 195 | block gas limit | 99.7% | 3,082,279 | 0 | 2.939 | 15,803 | 2.978 |
| Alternative 2 | 196 | 196 | block gas limit | 99.9% | 3,095,302 | 0 | 2.952 | 15,789 | 2.951 |
| Alternative 3 | 195 | 196 | block gas limit | 99.4% | 3,056,344 | 0 | 2.915 | 15,670 | 2.953 |
| Alternative 4 | 135 | 1,753 | MAX_BLOCK_WITNESS_BYTES, on the block's claim_witnesses | 7.7% | 2,122,088 | 0 | 2.024 | 15,714 | 2.024 |

Times, as median (95th percentile; standard deviation):

|  | Transactions | Admission by RPC, µs per transaction | Admission from a peer, µs per transaction | Block construction, ms | Import, sequential path, ms | Import, pipeline, all threads, ms | Import, pipeline, one execution thread, ms | Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Alternative 1 | 195 | 348.9 (356.4; 4.2) | 255.5 (260.6; 13.1) | 13.71 (13.81; 0.06) | 44.83 (45.80; 0.37) | 44.81 (45.32; 0.32) | 49.73 (50.26; 0.34) | 30 |
| Alternative 2 | 196 | 326.4 (331.8; 4.5) | 234.2 (239.7; 15.5) | 46.46 (46.61; 0.09) | 41.21 (42.06; 0.49) | 8.41 (8.83; 0.18) | 46.12 (46.34; 0.14) | 30 |
| Alternative 3 | 195 | 348.2 (352.5; 6.7) | 251.9 (256.5; 14.1) | 13.17 (13.23; 0.04) | 44.72 (45.86; 0.47) | 44.57 (45.08; 0.19) | 48.87 (49.39; 0.27) | 30 |
| Alternative 4 | 135 | 309.9 (312.6; 3.0) | 222.0 (224.1; 5.2) | 10.56 (10.65; 0.07) | 30.84 (31.13; 0.15) | 33.07 (33.49; 0.24) | 33.48 (34.12; 0.30) | 30 |
