#### Workload: transfer

One transaction:

|  | Canonical transaction, bytes | Signature bytes beside it | Submitted, bytes | Between peers, bytes | Signatures | Gas used | Gas reserved by the builder |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 180 | 0 | 180 | 182 | 1 | 26,038 | 122,822 |
| Alternative 1 | 216 | 7,740 | 7,965 | 8,073 | 1 | 56,445 | 153,237 |
| Alternative 2 | 7,947 | 0 | 7,947 | 7,950 | 1 | 519,009 | 519,009 |
| Alternative 3 | 144 | 7,740 | 7,893 | 8,001 | 1 | 55,666 | 152,494 |
| Alternative 4 | 167 | 7,740 | 7,918 | 7,921 | 1 | 66,878 | 163,746 |

The fullest block at a gas limit of 200,000,000:

|  | Transactions included | The gas limit alone admits (computed) | What stopped the builder | Block gas used | Block, bytes | of which aggregate proof | Block, MiB | Block bytes per transaction | Peer form of those transactions, MiB (computed) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 7,677 | 7,681 | block gas limit | 99.9% | 1,397,872 | 0 | 1.333 | 182 | 1.332 |
| Alternative 1 | 3,541 | 3,543 | block gas limit | 99.9% | 1,072,402 | 299,736 | 1.023 | 303 | 27.262 |
| Alternative 2 | 385 | 385 | block gas limit | 99.9% | 372,225 | 290,680 | 0.355 | 965 | 2.919 |
| Alternative 3 | 3,591 | 3,592 | block gas limit | 99.9% | 847,102 | 322,088 | 0.808 | 236 | 27.401 |
| Alternative 4 | 2,989 | 2,990 | block gas limit | 99.9% | 805,678 | 299,832 | 0.768 | 269 | 22.579 |

Times, as median (95th percentile; standard deviation):

|  | Transactions | Admission by RPC, µs per transaction | Admission from a peer, µs per transaction | Block construction, ms | Import, sequential path, ms | Import, pipeline, all threads, ms | Import, pipeline, one execution thread, ms | Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 256 | 59.2 (61.4; 3.9) | 56.7 (59.0; 5.6) | 9.54 (9.62; 0.11) | 8.83 (9.99; 0.48) | 3.01 (3.15; 0.09) | 9.72 (10.07; 0.34) | 30 |
| Baseline | 7,677 | 60.8 (62.5; 5.4) | 57.9 (59.5; 5.7) | 318.15 (320.23; 2.42) | 270.96 (272.83; 1.30) | 65.95 (68.52; 1.41) | 271.79 (274.22; 1.00) | 30 |
| Alternative 1 | 256 | 178.7 (183.3; 9.4) | 128.9 (134.4; 8.6) | 637.54 (659.01; 10.01) | 14.23 (15.85; 0.54) | 14.05 (15.37; 0.65) | 15.41 (15.96; 0.35) | 30 |
| Alternative 1 | 3,541 | 178.4 (182.4; 4.6) | 127.5 (129.4; 4.6) | 8,921.97 (9,003.06; 43.32) | 64.44 (67.61; 1.09) | 51.24 (53.04; 0.81) | 73.16 (74.24; 0.68) | 30 |
| Alternative 2 | 256 | 173.2 (178.3; 5.1) | 125.9 (129.8; 11.4) | 641.68 (648.14; 4.22) | 14.57 (16.59; 0.83) | 13.71 (14.76; 0.38) | 15.17 (15.79; 0.39) | 30 |
| Alternative 2 | 385 | 173.7 (177.7; 7.1) | 125.9 (129.9; 8.1) | 968.14 (981.29; 7.07) | 16.66 (17.96; 0.90) | 15.41 (16.67; 1.04) | 18.13 (18.98; 0.60) | 30 |
| Alternative 3 | 256 | 176.9 (181.9; 7.7) | 126.9 (131.2; 9.2) | 618.59 (630.33; 9.75) | 14.25 (16.00; 1.05) | 13.88 (14.55; 0.31) | 14.98 (15.71; 0.43) | 30 |
| Alternative 3 | 3,591 | 176.8 (181.2; 8.7) | 126.7 (128.5; 8.1) | 9,296.29 (9,363.31; 27.26) | 64.45 (66.15; 0.96) | 52.26 (54.01; 0.73) | 71.60 (72.64; 0.55) | 30 |
| Alternative 4 | 256 | 164.8 (169.1; 8.6) | 118.0 (123.4; 9.3) | 609.50 (613.67; 5.73) | 14.37 (16.20; 0.89) | 13.54 (14.03; 0.27) | 15.08 (15.69; 0.54) | 30 |
| Alternative 4 | 2,989 | 163.6 (167.4; 4.6) | 117.4 (119.3; 4.1) | 7,612.61 (7,664.11; 28.92) | 54.41 (58.05; 1.32) | 40.99 (41.63; 0.53) | 57.86 (58.81; 0.70) | 30 |

#### Workload: contract call

One transaction:

|  | Canonical transaction, bytes | Signature bytes beside it | Submitted, bytes | Between peers, bytes | Signatures | Gas used | Gas reserved by the builder |
|---|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 183 | 0 | 183 | 185 | 1 | 97,920 | 214,742 |
| Alternative 1 | 219 | 7,740 | 7,968 | 8,076 | 1 | 97,920 | 245,157 |
| Alternative 2 | 7,950 | 0 | 7,950 | 7,953 | 1 | 513,009 | 610,929 |
| Alternative 3 | 147 | 7,740 | 7,896 | 8,004 | 1 | 97,920 | 244,414 |
| Alternative 4 | 170 | 7,740 | 7,921 | 7,924 | 1 | 97,920 | 255,666 |

The fullest block at a gas limit of 200,000,000:

|  | Transactions included | The gas limit alone admits (computed) | What stopped the builder | Block gas used | Block, bytes | of which aggregate proof | Block, MiB | Block bytes per transaction | Peer form of those transactions, MiB (computed) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 2,041 | 2,042 | block gas limit | 99.9% | 378,243 | 0 | 0.361 | 185 | 0.360 |
| Alternative 1 | 2,040 | 2,042 | block gas limit | 99.9% | 760,524 | 308,956 | 0.725 | 372 | 15.712 |
| Alternative 2 | 389 | 389 | block gas limit | 99.8% | 372,120 | 288,568 | 0.355 | 955 | 2.950 |
| Alternative 3 | 2,040 | 2,042 | block gas limit | 99.9% | 613,516 | 308,828 | 0.585 | 300 | 15.572 |
| Alternative 4 | 2,040 | 2,042 | block gas limit | 99.9% | 661,629 | 310,044 | 0.631 | 324 | 15.416 |

Times, as median (95th percentile; standard deviation):

|  | Transactions | Admission by RPC, µs per transaction | Admission from a peer, µs per transaction | Block construction, ms | Import, sequential path, ms | Import, pipeline, all threads, ms | Import, pipeline, one execution thread, ms | Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | 256 | 59.0 (61.5; 4.9) | 56.7 (59.3; 5.7) | 9.52 (9.60; 0.16) | 9.04 (9.94; 0.34) | 2.86 (3.05; 0.09) | 9.51 (9.83; 0.22) | 30 |
| Baseline | 2,041 | 59.7 (61.3; 2.9) | 57.3 (59.2; 3.9) | 76.35 (76.95; 0.39) | 69.88 (70.79; 0.42) | 17.66 (18.48; 0.71) | 76.28 (77.12; 0.52) | 30 |
| Alternative 1 | 256 | 179.6 (184.3; 6.5) | 129.2 (134.3; 8.5) | 593.83 (600.17; 3.48) | 14.49 (15.26; 0.43) | 14.04 (14.49; 0.30) | 15.61 (16.27; 0.49) | 30 |
| Alternative 1 | 2,040 | 177.7 (181.5; 6.3) | 127.7 (129.7; 5.8) | 5,148.98 (5,429.31; 88.43) | 42.87 (43.87; 0.55) | 34.78 (35.40; 0.46) | 50.17 (50.96; 0.51) | 30 |
| Alternative 2 | 256 | 173.0 (178.3; 5.9) | 125.9 (131.1; 9.2) | 631.83 (655.38; 15.30) | 14.58 (15.40; 0.38) | 13.60 (14.09; 0.22) | 15.56 (16.24; 0.45) | 30 |
| Alternative 2 | 389 | 173.2 (178.0; 8.1) | 125.7 (128.9; 8.5) | 954.34 (972.68; 9.79) | 16.65 (21.20; 1.38) | 15.11 (15.78; 0.39) | 18.26 (18.66; 0.38) | 30 |
| Alternative 3 | 256 | 178.3 (182.9; 7.9) | 127.5 (131.6; 9.7) | 591.90 (602.16; 4.42) | 14.12 (14.84; 0.34) | 13.72 (14.18; 0.35) | 14.86 (15.63; 0.37) | 30 |
| Alternative 3 | 2,040 | 177.9 (181.1; 5.3) | 126.8 (128.7; 6.3) | 5,138.67 (5,155.17; 9.67) | 41.85 (43.48; 0.61) | 34.10 (35.28; 0.60) | 48.41 (49.42; 0.54) | 30 |
| Alternative 4 | 256 | 165.0 (171.5; 11.3) | 118.7 (125.9; 13.6) | 606.65 (618.45; 4.90) | 14.62 (15.68; 0.46) | 13.48 (14.68; 0.44) | 15.32 (16.04; 0.54) | 30 |
| Alternative 4 | 2,040 | 162.9 (166.9; 4.4) | 117.3 (119.2; 4.6) | 5,112.10 (5,212.65; 37.40) | 41.71 (42.78; 0.47) | 31.46 (32.27; 0.51) | 47.40 (49.99; 1.24) | 30 |

#### Workload: two signatures

One transaction:

|  | Canonical transaction, bytes | Signature bytes beside it | Submitted, bytes | Between peers, bytes | Signatures | Gas used | Gas reserved by the builder |
|---|---:|---:|---:|---:|---:|---:|---:|
| Alternative 1 | 314 | 15,480 | 15,806 | 16,014 | 2 | 91,841 | 187,017 |
| Alternative 2 | 15,786 | 0 | 15,786 | 15,789 | 2 | 1,018,940 | 1,018,940 |
| Alternative 3 | 182 | 15,480 | 15,674 | 15,880 | 2 | 89,226 | 186,006 |
| Alternative 4 | 226 | 15,480 | 15,720 | 15,723 | 2 | 114,054 | 208,510 |

The fullest block at a gas limit of 200,000,000:

|  | Transactions included | The gas limit alone admits (computed) | What stopped the builder | Block gas used | Block, bytes | of which aggregate proof | Block, MiB | Block bytes per transaction | Peer form of those transactions, MiB (computed) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Alternative 1 | 2,176 | 2,177 | block gas limit | 99.9% | 1,013,120 | 322,600 | 0.966 | 465 | 33.232 |
| Alternative 2 | 196 | 196 | block gas limit | 99.9% | 352,506 | 290,072 | 0.336 | 1,795 | 2.951 |
| Alternative 3 | 2,240 | 2,241 | block gas limit | 99.9% | 734,400 | 321,512 | 0.700 | 328 | 33.923 |
| Alternative 4 | 1,752 | 1,753 | block gas limit | 99.9% | 698,617 | 298,456 | 0.666 | 398 | 26.271 |

Times, as median (95th percentile; standard deviation):

|  | Transactions | Admission by RPC, µs per transaction | Admission from a peer, µs per transaction | Block construction, ms | Import, sequential path, ms | Import, pipeline, all threads, ms | Import, pipeline, one execution thread, ms | Iterations |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Alternative 1 | 256 | 338.1 (345.2; 8.4) | 238.3 (244.7; 11.0) | 1,220.94 (1,227.17; 3.57) | 14.77 (15.90; 0.47) | 14.66 (15.45; 0.28) | 16.06 (16.81; 0.39) | 30 |
| Alternative 1 | 2,176 | 332.9 (339.0; 7.3) | 235.5 (238.4; 5.8) | 11,130.12 (11,247.29; 46.83) | 45.67 (48.79; 1.12) | 39.14 (40.34; 0.60) | 52.53 (54.14; 0.66) | 30 |
| Alternative 2 | 196 | 330.7 (339.7; 8.6) | 239.1 (247.4; 18.3) | 957.96 (976.95; 8.77) | 14.40 (15.99; 0.63) | 13.78 (14.89; 0.44) | 15.10 (15.74; 0.37) | 30 |
| Alternative 3 | 256 | 334.9 (342.9; 5.2) | 236.0 (241.3; 12.1) | 1,255.05 (1,275.99; 10.93) | 14.76 (15.45; 0.42) | 14.40 (14.85; 0.18) | 16.08 (16.74; 0.42) | 30 |
| Alternative 3 | 2,240 | 330.3 (338.7; 7.2) | 234.8 (237.5; 6.3) | 11,382.56 (11,470.34; 35.28) | 45.21 (47.70; 1.04) | 39.08 (40.36; 0.79) | 50.74 (52.18; 0.79) | 30 |
| Alternative 4 | 256 | 308.2 (316.6; 7.5) | 219.0 (223.9; 14.0) | 1,230.71 (1,296.96; 22.04) | 14.59 (15.49; 0.37) | 14.11 (15.02; 0.35) | 16.01 (16.59; 0.46) | 30 |
| Alternative 4 | 1,752 | 306.8 (313.9; 5.0) | 217.1 (220.0; 6.3) | 8,866.20 (8,968.65; 41.38) | 37.85 (38.69; 0.44) | 30.25 (31.00; 0.49) | 41.24 (43.41; 1.04) | 30 |
