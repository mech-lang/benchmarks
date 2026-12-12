# Level 12 MechDeflate matcher and cost diagnostics on Apple M1

The published C11 archive has SHA-256 `af328169fa9ede9fa22b7942eedf2c8db297627606254c6eb2c871c417b87c85`.
Each diagnostic is one timed call per actor and file. The published row is drawn from the complete release run.
All listed streams were independently inflated and matched the frozen byte counts and hashes.

| Build | File | Mech (ms) | libdeflate (ms) | Mech/libdeflate |
| --- | --- | ---: | ---: | ---: |
| Published archive | mr | 2237.448 | 2267.660 | 0.98668× |
| Published archive | sao | 378.466 | 384.682 | 0.98384× |
| Published archive | x-ray | 349.006 | 344.552 | 1.01293× |
| Published archive | xml | 987.937 | 1218.855 | 0.81055× |
| Pair stores in the cost solver | mr | 2259.937 | 2272.613 | 0.99442× |
| Pair stores in the cost solver | sao | 366.339 | 384.734 | 0.95219× |
| Pair stores in the cost solver | x-ray | 350.699 | 345.549 | 1.01491× |
| Pair stores in the cost solver | xml | 993.709 | 1218.105 | 0.81578× |
| Earlier matcher | mr | 2275.194 | 2269.629 | 1.00245× |
| Earlier matcher | sao | 371.787 | 392.426 | 0.94741× |
| Earlier matcher | x-ray | 350.255 | 351.873 | 0.99540× |
| Earlier matcher | xml | 990.128 | 1230.444 | 0.80469× |
| Earlier matcher with stable costs | mr | 2275.179 | 2274.591 | 1.00026× |
| Earlier matcher with stable costs | sao | 365.032 | 384.813 | 0.94860× |
| Earlier matcher with stable costs | x-ray | 345.901 | 345.048 | 1.00247× |
| Earlier matcher with stable costs | xml | 987.180 | 1221.685 | 0.80805× |
| Earlier matcher with prefix alphabet test | mr | 2286.660 | 2269.887 | 1.00739× |
| Earlier matcher with prefix alphabet test | sao | 364.980 | 384.745 | 0.94863× |
| Earlier matcher with prefix alphabet test | x-ray | 349.951 | 345.444 | 1.01305× |
| Earlier matcher with prefix alphabet test | xml | 987.016 | 1218.937 | 0.80973× |
| Arithmetic distance lookup | mr | 2536.894 | 2361.775 | 1.07415× |
| Arithmetic distance lookup | sao | 429.791 | 401.711 | 1.06990× |
| Arithmetic distance lookup | x-ray | 423.753 | 359.611 | 1.17836× |
| Arithmetic distance lookup | xml | 1225.357 | 1263.668 | 0.96968× |
| Write cache header before observation | mr | 2362.145 | 2285.808 | 1.03340× |
| Write cache header before observation | sao | 402.652 | 385.311 | 1.04501× |
| Write cache header before observation | x-ray | 382.163 | 348.065 | 1.09796× |
| Write cache header before observation | xml | 1022.545 | 1239.773 | 0.82478× |
| Carry a separate literal | mr | 3300.306 | 2276.128 | 1.44997× |
| Carry a separate literal | sao | 524.969 | 386.296 | 1.35898× |
| Carry a separate literal | x-ray | 522.878 | 347.165 | 1.50614× |
| Carry a separate literal | xml | 1208.403 | 1219.174 | 0.99117× |
| Write cache header before observation with rebound profile | mr | 2306.981 | 2286.541 | 1.00894× |
| Write cache header before observation with rebound profile | sao | 376.046 | 385.357 | 0.97584× |
| Write cache header before observation with rebound profile | x-ray | 358.236 | 358.809 | 0.99840× |
| Write cache header before observation with rebound profile | xml | 996.891 | 1225.506 | 0.81345× |
| Pack literal into the lookahead hash | mr | 2309.162 | 2269.220 | 1.01760× |
| Pack literal into the lookahead hash | sao | 394.664 | 385.958 | 1.02256× |
| Pack literal into the lookahead hash | x-ray | 381.436 | 345.513 | 1.10397× |
| Pack literal into the lookahead hash | xml | 1011.839 | 1219.018 | 0.83004× |
| Pack prefix into the lookahead hash | mr | 2295.193 | 2270.135 | 1.01104× |
| Pack prefix into the lookahead hash | sao | 391.989 | 385.237 | 1.01753× |
| Pack prefix into the lookahead hash | x-ray | 382.930 | 349.236 | 1.09648× |
| Pack prefix into the lookahead hash | xml | 1005.688 | 1219.446 | 0.82471× |
| Fuse the three-byte prefix compare | mr | 2277.974 | 2269.046 | 1.00393× |
| Fuse the three-byte prefix compare | sao | 365.615 | 384.992 | 0.94967× |
| Fuse the three-byte prefix compare | x-ray | 348.574 | 346.715 | 1.00536× |
| Fuse the three-byte prefix compare | xml | 988.355 | 1219.427 | 0.81051× |
| Cache four matcher spill slots | mr | 2268.344 | 2276.473 | 0.99643× |
| Cache four matcher spill slots | sao | 367.127 | 385.827 | 0.95153× |
| Cache four matcher spill slots | x-ray | 348.743 | 345.252 | 1.01011× |
| Cache four matcher spill slots | xml | 986.678 | 1224.010 | 0.80610× |
| Cache four matcher spill slots and split paired reloads | mr | 2274.226 | 2271.667 | 1.00113× |
| Cache four matcher spill slots and split paired reloads | sao | 366.462 | 384.977 | 0.95191× |
| Cache four matcher spill slots and split paired reloads | x-ray | 348.156 | 345.065 | 1.00896× |
| Cache four matcher spill slots and split paired reloads | xml | 987.906 | 1219.135 | 0.81033× |

The packed lookahead trials emitted both proven write prefetches. Their solver profile was retained, and the changed matcher was measured before transferring its full register profile.
The reordering and fused comparison trials used transferred matcher profiles with verified corresponding blocks.
For the published release, use the complete fixture traversals and Silesia runs in the sibling archive evidence.
