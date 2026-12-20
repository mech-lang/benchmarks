# M1 fixture repeat in both orders

With both compressors reusing setup, the Level 6 natural text fixtures at 1, 4 and 8 KiB lost in both orders. The fresh 8 KiB case won both repeats after losing the [full run](../comparison-30/findings.md). Keep the full score. The short calls improved in both orders while remaining slower than libdeflate.

The [plan](PLAN.md) and [collector](repeat.py) were [committed before timing](https://github.com/mech-lang/benchmarks/commit/60236f73f5a7bd256bb5b2f4f508dcf4d4cfb91c). We ran tuned 28, tuned 30, default 28 and default 30 in separate processes, then reversed both the build and case order. Each pass includes all 81 fixtures per level, both setup policies and the two alternating inputs. Silesia is measured in the full run only.

## Wins and regressions

Each fixture count is out of 81, in level 6 reuse, level 6 fresh, level 12 reuse and level 12 fresh order. An asterisk marks an independent median win that failed the paired check. The last three columns count increases from build 28 to 30 among all 324 fixture comparisons in that order.

| Settings | Order | 28 wins | 30 wins | Mech slower | C slower | Mech/C rose |
|---|---|---|---|---:|---:|---:|
| Tuned | published | 70 / 80 / 76 / 81 | 71 / 81 / 76 / 81 | 55 | 65 | 101 |
| Tuned | reverse | 71 / 81 / 78 / 81 | 71 / 81 / 77 / 81 | 171 | 144 | 181 |
| Default | published | 49 / 58 / 3 / 6 | 49 / 58 / 3 / 6 | 113 | 192 | 89 |
| Default | reverse | 49 / 58 / 4\* / 7 | 49 / 58 / 4\* / 7 | 187 | 180 | 189 |

Under the paired check, both reverse default Level 12 reuse counts fall from four to three. All tuned fixture verdicts agree across scoring methods within each repeat. [Every count](results/counts.csv) and [all 1,312 changes](results/changes.csv) include the underlying comparisons in their original orders, with the controls in the changes file.

## Text cases

Each cell shows elapsed µs per call as Mech / libdeflate, followed by the number of rounds Mech won out of 12. Both compressors have the same setup policy within a cell.

| Input | Setup | Published 28 | Published 30 | Reverse 28 | Reverse 30 |
|---|---|---:|---:|---:|---:|
| L6 Natural 1 KiB | reuse | 13.437 / 9.972 (0) | 12.958 / 10.202 (0) | 12.104 / 9.643 (0) | 12.111 / 9.296 (0) |
| L6 Natural 1 KiB | fresh | 13.794 / 13.716 (5) | 13.280 / 13.810 (10) | 12.552 / 12.939 (12) | 12.578 / 12.969 (12) |
| L6 Reymont 1 KiB | reuse | 13.128 / 9.997 (0) | 12.778 / 10.101 (0) | 12.131 / 9.304 (0) | 12.237 / 9.644 (0) |
| L6 Reymont 1 KiB | fresh | 13.743 / 13.744 (8) | 13.448 / 13.828 (12) | 12.576 / 12.964 (12) | 12.711 / 12.942 (12) |
| L6 Natural 4 KiB | reuse | 25.312 / 24.562 (2) | 24.827 / 24.649 (4) | 23.182 / 22.982 (1) | 23.170 / 23.027 (3) |
| L6 Natural 4 KiB | fresh | 25.658 / 28.307 (12) | 25.405 / 28.217 (11) | 23.720 / 26.426 (12) | 23.673 / 26.574 (12) |
| L6 Natural 8 KiB | reuse | 56.188 / 54.819 (4) | 56.028 / 55.827 (5) | 53.923 / 52.931 (5) | 53.625 / 52.465 (5) |
| L6 Natural 8 KiB | fresh | 58.417 / 61.333 (8) | 58.729 / 62.514 (7) | 55.014 / 59.146 (7) | 55.722 / 58.507 (7) |
| L12 Natural 1 KiB | reuse | 56.675 / 55.899 (2) | 56.639 / 56.276 (3) | 52.548 / 52.562 (6) | 52.753 / 52.407 (2) |
| L12 Natural 1 KiB | fresh | 57.750 / 60.532 (12) | 56.976 / 60.411 (11) | 52.791 / 56.583 (12) | 53.081 / 56.347 (12) |
| L12 Reymont 1 KiB | reuse | 56.569 / 56.077 (3) | 56.961 / 56.361 (3) | 52.405 / 52.487 (10) | 52.565 / 52.587 (8) |
| L12 Reymont 1 KiB | fresh | 57.390 / 60.718 (12) | 58.034 / 60.429 (11) | 52.765 / 56.487 (12) | 52.864 / 56.587 (12) |

Level 6 reuse lost all 12 rounds on both 1 KiB text records in both build 30 repeats. Level 12 reuse lost the natural 1 KiB comparison twice. Its Reymont counterpart changed from three to eight wins when we reversed the order. The [paired differences](results/cases.csv) preserve the margins.

## Short calls with reuse

These are the medians over the nine relevant fixtures up through eight bytes at Level 6 and seven at Level 12. The ratio is the median of the per-case ratios. Each time is ns per call.

| Settings | Order | Mech 28 | Mech 30 | C 28 | C 30 | Ratio 28 | Ratio 30 |
|---|---|---:|---:|---:|---:|---:|---:|
| Tuned | published | 24.496 | 23.193 | 16.032 | 15.869 | 1.532 | 1.463 |
| Tuned | reverse | 22.868 | 22.299 | 15.137 | 15.137 | 1.515 | 1.473 |
| Default | published | 143.025 | 141.928 | 15.137 | 15.137 | 9.452 | 9.417 |
| Default | reverse | 142.090 | 142.293 | 15.137 | 15.137 | 9.414 | 9.403 |

The tuned direction matches the [short-only experiment](../proof-30/short/cases.csv). Default changed direction across orders here, after getting slower in both short-only passes. Larger inputs show substantial order dependence. A drop in elapsed time alone cannot establish the cause.

## Timed work

Each entry is total elapsed / process CPU seconds over both policies including alternating controls. The [per-policy totals](results/totals.csv) include call and worker start counts. Threads are the maximum observed by each peer across those cases.

| Build | Order | Mech elapsed / CPU | C elapsed / CPU | Threads Mech / C |
|---|---|---:|---:|---:|
| 28 | published | 10.664 / 10.680 | 16.069 / 16.062 | 4 / 1 |
| 28 | reverse | 10.047 / 10.066 | 15.217 / 15.218 | 4 / 1 |
| 30 | published | 10.275 / 10.294 | 15.462 / 15.461 | 4 / 1 |
| 30 | reverse | 10.063 / 10.082 | 15.207 / 15.208 | 4 / 1 |
| default28 | published | 24.227 / 24.228 | 15.397 / 15.397 | 1 / 1 |
| default28 | reverse | 24.161 / 24.160 | 15.406 / 15.406 | 1 / 1 |
| default30 | published | 24.208 / 24.208 | 15.402 / 15.403 | 1 / 1 |
| default30 | reverse | 24.036 / 24.037 | 15.190 / 15.191 | 1 / 1 |

## Reproduce the tables

Replay the [eight raw logs](raw/) from this directory into a fresh directory. Both independent replays matched every committed CSV byte for byte. The [2,624 scores](results/cases.csv) retain elapsed time, CPU, threads, ratios, per-round outcomes, the v3 decision and the paired decision.

```sh
python3 -B repeat.py replay raw FRESH_DIRECTORY
diff -rq results FRESH_DIRECTORY
```
