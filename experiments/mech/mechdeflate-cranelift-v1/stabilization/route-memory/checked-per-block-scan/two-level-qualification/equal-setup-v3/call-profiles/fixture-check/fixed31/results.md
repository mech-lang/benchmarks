# Matched fixture results on Apple M1

Each cell gives v3 wins / wins under both v3 and the paired audit, out of 81. The two alternating controls per policy are preserved separately. The [full rows](results/cases.csv) include elapsed time, process CPU, threads, ratios and round counts. See the [timing plan](PLAN.md) and [raw logs](raw/).

| Build | Order | L6 reuse | L6 fresh | L12 reuse | L12 fresh |
|---|---:|---:|---:|---:|---:|
| 28 | published | 71 / 71 | 81 / 81 | 76 / 76 | 81 / 81 |
| check31 | published | 71 / 71 | 81 / 81 | 77 / 77 | 81 / 81 |
| check31-pair | published | 71 / 71 | 81 / 81 | 76 / 76 | 81 / 81 |
| default28 | published | 49 / 49 | 58 / 58 | 3 / 3 | 6 / 6 |
| 28 | reverse | 71 / 71 | 81 / 81 | 76 / 76 | 81 / 81 |
| check31 | reverse | 71 / 71 | 81 / 81 | 76 / 76 | 80 / 80 |
| check31-pair | reverse | 72 / 71 | 81 / 81 | 75 / 75 | 81 / 81 |
| default28 | reverse | 50 / 50 | 58 / 58 | 3 / 3 | 7 / 7 |

## Regressions

All 324 fixture comparisons in each order count. Changes in controls are included in the [complete deltas](results/changes.csv). A positive time change means slower.

| Change | Order | Gained | Lost | Mech slower | C slower | Mech/C rose |
|---|---:|---:|---:|---:|---:|---:|
| 28 → check31 | published | 1 | 0 | 47 | 34 | 146 |
| 28 → check31-pair | published | 0 | 0 | 50 | 35 | 140 |
| check31 → check31-pair | published | 0 | 1 | 164 | 183 | 142 |
| 28 → check31 | reverse | 2 | 3 | 226 | 159 | 225 |
| 28 → check31-pair | reverse | 2 | 2 | 185 | 167 | 185 |
| check31 → check31-pair | reverse | 4 | 3 | 94 | 149 | 99 |

## Text records

Every cell gives per-call median µs as Mech / libdeflate, followed by the number of rounds Mech won out of twelve. The order changes both the build sequence and the fixture sequence.


### Level 6

| Case | Setup | Order | 28 | check31 | check31-pair | default28 |
|---|---:|---:|---:|---:|---:|---:|
| prefix-natural-1024 | reuse | published | 13.190 / 10.213 (0) | 11.819 / 9.647 (0) | 11.412 / 9.493 (0) | 18.208 / 9.435 (0) |
| prefix-natural-1024 | reuse | reverse | 12.156 / 9.645 (0) | 11.852 / 9.286 (0) | 11.558 / 9.656 (0) | 18.501 / 9.546 (0) |
| prefix-natural-1024 | fresh | published | 13.348 / 13.807 (11) | 12.280 / 12.770 (12) | 11.862 / 12.772 (12) | 18.688 / 12.962 (0) |
| prefix-natural-1024 | fresh | reverse | 12.628 / 12.953 (12) | 12.302 / 12.970 (12) | 12.001 / 12.960 (12) | 19.005 / 13.041 (0) |
| reymont-prefix-1024 | reuse | published | 12.714 / 9.990 (0) | 11.829 / 9.489 (0) | 11.411 / 9.675 (0) | 18.183 / 9.441 (0) |
| reymont-prefix-1024 | reuse | reverse | 12.120 / 9.623 (0) | 11.929 / 9.669 (0) | 11.560 / 9.659 (0) | 18.476 / 9.653 (0) |
| reymont-prefix-1024 | fresh | published | 13.375 / 13.882 (8) | 12.288 / 12.747 (12) | 11.857 / 12.946 (12) | 18.718 / 12.993 (0) |
| reymont-prefix-1024 | fresh | reverse | 12.597 / 12.947 (12) | 12.395 / 12.966 (12) | 12.007 / 12.959 (12) | 18.933 / 12.947 (0) |
| prefix-natural-4096 | reuse | published | 24.997 / 24.426 (0) | 23.295 / 22.836 (2) | 23.360 / 23.006 (1) | 46.089 / 23.077 (0) |
| prefix-natural-4096 | reuse | reverse | 23.396 / 22.949 (1) | 23.315 / 23.039 (1) | 23.336 / 23.476 (9) | 45.973 / 23.137 (0) |
| prefix-natural-4096 | fresh | published | 25.030 / 28.372 (12) | 23.821 / 26.434 (12) | 23.851 / 26.601 (12) | 46.574 / 26.836 (0) |
| prefix-natural-4096 | fresh | reverse | 23.917 / 26.280 (12) | 23.771 / 26.622 (12) | 23.816 / 27.051 (12) | 46.304 / 26.911 (0) |
| prefix-natural-8192 | reuse | published | 57.528 / 55.757 (4) | 53.819 / 50.722 (4) | 52.306 / 52.208 (5) | 98.299 / 57.361 (0) |
| prefix-natural-8192 | reuse | reverse | 54.125 / 50.618 (5) | 53.785 / 52.389 (6) | 51.090 / 52.410 (6) | 98.368 / 55.736 (0) |
| prefix-natural-8192 | fresh | published | 58.882 / 62.438 (7) | 56.014 / 57.597 (6) | 57.063 / 58.278 (7) | 100.715 / 59.702 (0) |
| prefix-natural-8192 | fresh | reverse | 55.597 / 57.708 (6) | 55.111 / 57.479 (8) | 55.000 / 57.944 (8) | 98.826 / 61.354 (0) |

### Level 12

| Case | Setup | Order | 28 | check31 | check31-pair | default28 |
|---|---:|---:|---:|---:|---:|---:|
| prefix-natural-1024 | reuse | published | 56.464 / 56.305 (4) | 52.546 / 52.569 (6) | 52.651 / 52.614 (6) | 148.550 / 52.753 (0) |
| prefix-natural-1024 | reuse | reverse | 52.515 / 52.763 (10) | 56.204 / 52.448 (0) | 52.815 / 52.781 (7) | 148.378 / 52.575 (0) |
| prefix-natural-1024 | fresh | published | 57.406 / 61.350 (12) | 53.083 / 56.522 (12) | 52.974 / 56.810 (12) | 148.754 / 56.622 (0) |
| prefix-natural-1024 | fresh | reverse | 53.001 / 56.745 (12) | 56.518 / 56.460 (5) | 53.243 / 56.753 (12) | 148.723 / 56.733 (0) |
| reymont-prefix-1024 | reuse | published | 56.240 / 56.065 (4) | 52.906 / 52.731 (2) | 52.899 / 52.622 (2) | 148.359 / 52.570 (0) |
| reymont-prefix-1024 | reuse | reverse | 52.586 / 52.605 (8) | 55.515 / 52.804 (0) | 52.718 / 52.771 (8) | 148.717 / 52.601 (0) |
| reymont-prefix-1024 | fresh | published | 57.772 / 60.573 (11) | 53.257 / 56.785 (12) | 53.272 / 56.706 (12) | 148.688 / 56.710 (0) |
| reymont-prefix-1024 | fresh | reverse | 52.918 / 56.755 (12) | 55.965 / 56.674 (12) | 53.088 / 56.776 (12) | 149.093 / 56.785 (0) |
| prefix-natural-4096 | reuse | published | 310.223 / 335.452 (12) | 286.452 / 315.018 (12) | 284.274 / 315.946 (12) | 725.333 / 314.693 (0) |
| prefix-natural-4096 | reuse | reverse | 284.491 / 315.801 (12) | 289.640 / 313.890 (12) | 285.688 / 314.482 (12) | 723.137 / 312.565 (0) |
| prefix-natural-4096 | fresh | published | 307.438 / 352.649 (12) | 287.979 / 324.295 (12) | 286.080 / 323.887 (12) | 725.366 / 319.574 (0) |
| prefix-natural-4096 | fresh | reverse | 287.051 / 324.649 (12) | 290.690 / 325.771 (12) | 286.792 / 324.613 (12) | 724.428 / 320.676 (0) |
| prefix-natural-8192 | reuse | published | 813.111 / 902.208 (12) | 763.021 / 847.653 (12) | 764.160 / 845.694 (12) | 1632.597 / 825.264 (0) |
| prefix-natural-8192 | reuse | reverse | 763.611 / 844.090 (12) | 764.174 / 842.035 (12) | 759.243 / 843.708 (12) | 1633.930 / 825.694 (0) |
| prefix-natural-8192 | fresh | published | 812.840 / 917.528 (12) | 770.167 / 862.812 (12) | 766.847 / 860.347 (12) | 1636.549 / 833.500 (0) |
| prefix-natural-8192 | fresh | reverse | 763.625 / 860.889 (12) | 766.951 / 861.562 (12) | 761.097 / 857.146 (12) | 1635.819 / 836.417 (0) |

## Total timed work

Elapsed / process CPU seconds across both levels including the alternating controls. CPU includes worker threads. The [totals](results/totals.csv) include calls and worker starts.

| Build | Order | Setup | Mech elapsed / CPU | C elapsed / CPU | Threads Mech / C |
|---|---:|---:|---:|---:|---:|
| 28 | published | reuse | 5.293 / 5.302 | 7.724 / 7.720 | 4 / 1 |
| 28 | published | fresh | 5.325 / 5.332 | 8.274 / 8.271 | 4 / 1 |
| check31 | published | reuse | 5.070 / 5.079 | 7.426 / 7.426 | 4 / 1 |
| check31 | published | fresh | 5.101 / 5.110 | 7.980 / 7.980 | 4 / 1 |
| check31-pair | published | reuse | 5.095 / 5.105 | 7.452 / 7.452 | 4 / 1 |
| check31-pair | published | fresh | 5.111 / 5.121 | 7.975 / 7.976 | 4 / 1 |
| default28 | published | reuse | 12.084 / 12.084 | 7.410 / 7.411 | 1 / 1 |
| default28 | published | fresh | 12.143 / 12.143 | 7.958 / 7.959 | 1 / 1 |
| 28 | reverse | reuse | 5.006 / 5.015 | 7.280 / 7.280 | 4 / 1 |
| 28 | reverse | fresh | 5.033 / 5.043 | 7.791 / 7.792 | 4 / 1 |
| check31 | reverse | reuse | 5.024 / 5.032 | 7.350 / 7.350 | 4 / 1 |
| check31 | reverse | fresh | 5.043 / 5.052 | 7.846 / 7.846 | 4 / 1 |
| check31-pair | reverse | reuse | 5.020 / 5.029 | 7.329 / 7.330 | 4 / 1 |
| check31-pair | reverse | fresh | 5.041 / 5.050 | 7.825 / 7.826 | 4 / 1 |
| default28 | reverse | reuse | 12.040 / 12.041 | 7.381 / 7.382 | 1 / 1 |
| default28 | reverse | fresh | 12.088 / 12.087 | 7.882 / 7.882 | 1 / 1 |
