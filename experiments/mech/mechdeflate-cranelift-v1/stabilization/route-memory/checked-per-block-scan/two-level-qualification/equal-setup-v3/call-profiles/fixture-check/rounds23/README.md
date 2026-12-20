# Two seven-byte gains survive a paired timing check

The last two M1 trials improved the seven-byte case with a prefix at both levels. The empty Level 6 pass on check23e depends on how the rounds are summarized. Mech was slower in 11 of 12 rounds. No trial meets the joint target. The [last complete qualification](../../../history-workers/comparison-17/findings.md) remains at 358/372 with all four tuned Silesia groups at 12/12. Every one of those 48 full-file wins also passes the paired check. Only the default and tuned 17 runs include Silesia.

## Reading the scores

Each score column shows **original / paired** out of 81. The [original v3 score](../../../PLAN.md) divides the median Mech time by the median C time. The additional diagnostic pairs the two measurements from the same round and setup policy, then takes the median of Mech minus C. A zero or negative difference passes. Reversing the peers changes the sign of that difference. The audit is retrospective. It keeps all rounds, both setup policies, all original decisions and all raw times. It makes no statistical confidence claim.

| Build | L6 reuse | L6 fresh | L12 reuse | L12 fresh | Combined out of 324 | Short Mech / C ns |
|---|---:|---:|---:|---:|---:|---:|
| default17 | 49 / 49 | 58 / 58 | 3 / 3 | 7 / 7 | 117 / 117 | 151.77 / 15.99 |
| tuned17 | 72 / 71 | 81 / 81 | 76 / 76 | 81 / 81 | 310 / 309 | 24.09 / 15.91 |
| check19b | 69 / 69 | 80 / 80 | 76 / 76 | 81 / 80 | 306 / 305 | 20.30 / 16.11 |
| check23 | 71 / 71 | 81 / 81 | 76 / 76 | 81 / 81 | 309 / 309 | 19.45 / 15.87 |
| check23b | 71 / 70 | 79 / 79 | 76 / 76 | 81 / 81 | 307 / 306 | 18.27 / 15.87 |
| check23c | 73 / 72 | 79 / 79 | 76 / 77 | 81 / 81 | 309 / 309 | 17.66 / 15.87 |
| check23d | 72 / 72 | 81 / 81 | 77 / 77 | 81 / 81 | 311 / 311 | 17.78 / 15.99 |
| check23e | 73 / 72 | 81 / 80 | 77 / 77 | 81 / 81 | 312 / 310 | 17.74 / 16.11 |

The short columns give medians across the same nine reused cases for every build. The final trial went from 24.09 to 17.74 ns relative to tuned 17. C went from 15.91 to 16.11 ns. Check23d has the most paired fixture passes. Neither method finds a win on the alternating Level 6 control with reuse.

## Why the empty pass is fragile

On [check23e](../check23e/m1/raw.txt) the empty Level 6 case came first. Mech dropped from about 53 ns to 17 ns in round seven and C from about 36 ns to 14 ns in round eight, counting from one. The two separate medians were 35.24 and 36.05 ns. Pairing each round gives a median difference of **+9.12 ns**. Only the transition round favored Mech. The transcript cannot establish what caused the speed shift. The [seven disagreements](disagreements.csv) include the earlier tuned 17 pass on reused natural 8 KiB. That case split six rounds each and the paired median was 409.5 ns slower for Mech.

| Level | Reused case | Tuned 17 | check23 | check23b | check23c | check23d | check23e | check23e rounds faster / tied / slower |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 6 | empty | 22.95 / 13.83 | 62.17 / 36.01 | 54.97 / 36.46 | 36.17 / 25.72 | 18.03 / 14.08 | 35.24 / 36.05 | 1 / 0 / 11 |
| 12 | empty | 22.26 / 13.51 | 19.45 / 13.83 | 17.90 / 14.04 | 17.25 / 13.47 | 17.17 / 13.55 | 17.13 / 13.39 | 0 / 0 / 12 |
| 6 | one-stored | 24.46 / 16.11 | 19.17 / 15.79 | 18.07 / 15.83 | 17.78 / 15.87 | 17.66 / 15.87 | 17.13 / 16.11 | 1 / 0 / 11 |
| 12 | one-stored | 24.33 / 16.03 | 19.25 / 15.75 | 18.03 / 15.71 | 17.42 / 15.67 | 17.58 / 15.75 | 17.42 / 15.95 | 0 / 0 / 12 |
| 6 | seven-stored-prefix | 24.90 / 18.35 | 19.65 / 17.78 | 18.07 / 18.07 | 17.66 / 18.23 | 18.39 / 18.59 | 17.90 / 18.15 | 8 / 1 / 3 |
| 12 | seven-stored-prefix | 24.41 / 17.95 | 19.29 / 17.82 | 18.80 / 18.59 | 17.78 / 17.74 | 17.78 / 18.03 | 17.94 / 18.23 | 9 / 0 / 3 |
| 6 | eight-literals | 23.92 / 15.62 | 19.37 / 15.75 | 18.27 / 15.87 | 17.50 / 16.03 | 17.66 / 15.99 | 17.74 / 15.99 | 0 / 0 / 12 |
| 6 | eight-overlap | 23.72 / 15.71 | 19.49 / 15.87 | 18.59 / 16.19 | 17.86 / 15.83 | 18.23 / 16.56 | 18.19 / 16.11 | 0 / 0 / 12 |
| 6 | eight-literals-prefix | 24.09 / 15.91 | 19.82 / 15.95 | 18.39 / 15.75 | 17.42 / 15.71 | 18.27 / 16.48 | 17.58 / 16.11 | 0 / 0 / 12 |

The cells give Mech / C elapsed ns. Both seven-byte cases won nine rounds on check23d. On check23e Level 6 won eight and tied once, and Level 12 won nine. Their paired advantages were about 0.41 ns. Further independent measurements are needed. The [full audit](paired.csv) records every decision, elapsed time, CPU time, thread count, per-round win count and median difference. [Counts](counts.csv) include the number passing both methods and the number winning a strict majority of rounds.

## Regressions and remaining gaps

The [complete changes](../results23e/all.csv) cover all 324 fixture comparisons and four alternating controls. Each change is relative to tuned 17. A positive time change means a slower call. The table lists every change in the original pass set relative to that same build.

| Trial | Gained | Lost | Slower Mech / C rows |
|---|---|---|---:|
| [check23](../BUILD-23.md) | None | L6 reuse prefix-natural-8192 | 182 / 174 |
| [check23b](../BUILD-23b.md) | L6 reuse seven-stored-prefix, L6 reuse prefix-natural-4096 | L6 reuse prefix-natural-8192, L6 reuse prefix-natural-131072, L6 fresh prefix-natural-131072, L6 reuse prefix-natural-262144, L6 fresh prefix-natural-262144 | 190 / 162 |
| [check23c](../BUILD-23c.md) | L6 reuse seven-stored-prefix | L6 fresh reymont-prefix-1024, L6 fresh prefix-natural-1024 | 177 / 178 |
| [check23d](../BUILD-23d.md) | L6 reuse seven-stored-prefix, L12 reuse seven-stored-prefix | L6 reuse prefix-natural-8192 | 174 / 180 |
| [check23e](../BUILD-23e.md) | L6 reuse empty, L6 reuse seven-stored-prefix, L12 reuse seven-stored-prefix | L6 reuse prefix-natural-8192 | 180 / 177 |

The largest fresh text regressions on check23c were Reymont 1 KiB at 19.79 µs and natural 1 KiB at 19.71 µs, up from 13.49 and 13.35 µs. They disappeared in the next two builds. A shared input hash explains why these two rows should be read together. The same machine code for the checked programs does not guarantee that surrounding code placement and scheduling are unchanged. These measurements alone cannot attribute changes on the longer calls to the short-call wrapper.

The following table shows every remaining fixture loss on the final trial by either method. Times are ns per call. All rows are retained even when the paired verdict differs.

| Level | Policy | Case | Mech elapsed / CPU | C elapsed / CPU | Max threads Mech / C | Original / paired |
|---|---|---|---:|---:|---:|---|
| 6 | reuse | empty | 35.24 / 35.16 | 36.05 / 36.13 | 1 / 1 | pass / loss |
| 12 | reuse | empty | 17.13 / 17.58 | 13.39 / 13.67 | 1 / 1 | loss / loss |
| 6 | reuse | one-stored | 17.13 / 17.58 | 16.11 / 16.60 | 1 / 1 | loss / loss |
| 12 | reuse | one-stored | 17.42 / 17.58 | 15.95 / 17.58 | 1 / 1 | loss / loss |
| 6 | reuse | eight-literals | 17.74 / 19.53 | 15.99 / 15.62 | 1 / 1 | loss / loss |
| 6 | reuse | eight-overlap | 18.19 / 19.53 | 16.11 / 15.62 | 1 / 1 | loss / loss |
| 6 | reuse | eight-literals-prefix | 17.58 / 17.58 | 16.11 / 16.60 | 1 / 1 | loss / loss |
| 6 | reuse | reymont-prefix-1024 | 12873.66 / 12870.97 | 10039.66 / 10064.52 | 1 / 1 | loss / loss |
| 12 | reuse | reymont-prefix-1024 | 56559.81 / 56580.65 | 55944.89 / 55951.61 | 1 / 1 | loss / loss |
| 6 | reuse | prefix-natural-1024 | 13008.74 / 13032.26 | 10174.74 / 10177.42 | 1 / 1 | loss / loss |
| 12 | reuse | prefix-natural-1024 | 57005.37 / 57016.13 | 55967.06 / 55983.87 | 1 / 1 | loss / loss |
| 6 | reuse | prefix-natural-4096 | 25205.36 / 25214.29 | 24110.07 / 24142.86 | 1 / 1 | loss / loss |
| 6 | reuse | prefix-natural-8192 | 56257.00 / 56333.33 | 56062.50 / 56000.00 | 1 / 1 | loss / loss |
| 6 | fresh | prefix-natural-8192 | 59354.17 / 59333.33 | 61437.50 / 61833.33 | 1 / 1 | pass / loss |

## Elapsed and process CPU totals

Each entry is seconds elapsed / CPU / maximum threads, including worker CPU. These sums cover 129,480 calls per role across fixtures and controls. Batch counts weight the totals. They do not set any verdict. [Exact totals](../results23e/totals.csv) are in nanoseconds.

| Build | Mech reuse | C reuse | Mech fresh | C fresh |
|---|---:|---:|---:|---:|
| default17 | 12.759 / 12.752 / 1 | 7.759 / 7.756 / 1 | 12.802 / 12.796 / 1 | 8.308 / 8.303 / 1 |
| tuned17 | 5.313 / 5.319 / 4 | 7.763 / 7.759 / 1 | 5.343 / 5.351 / 4 | 8.322 / 8.317 / 1 |
| check19b | 5.319 / 5.327 / 4 | 7.749 / 7.745 / 1 | 5.353 / 5.361 / 4 | 8.307 / 8.303 / 1 |
| check23 | 5.310 / 5.317 / 4 | 7.771 / 7.765 / 1 | 5.344 / 5.351 / 4 | 8.319 / 8.314 / 1 |
| check23b | 5.326 / 5.334 / 4 | 7.717 / 7.713 / 1 | 5.357 / 5.364 / 4 | 8.268 / 8.263 / 1 |
| check23c | 5.313 / 5.322 / 4 | 7.785 / 7.779 / 1 | 5.345 / 5.353 / 4 | 8.344 / 8.337 / 1 |
| check23d | 5.305 / 5.313 / 4 | 7.771 / 7.768 / 1 | 5.340 / 5.347 / 4 | 8.337 / 8.332 / 1 |
| check23e | 5.303 / 5.311 / 4 | 7.772 / 7.769 / 1 | 5.336 / 5.345 / 4 | 8.332 / 8.328 / 1 |

## Verification and scope

All five plans and build identities were committed before timing. Each new worker used the same compiler-produced objects, inputs, capacity rules, work limit, active-scope guard, lease semantics, C peer and caller source. The measured hosts were independently linked. From check23b onward the archive and C11 header are a matched pair with new internal functions. Adopting this design would require a review of that interface, a fresh compiler build and complete qualification. No change to the production compiler or tuning is selected here.

The [pins](../check23e/pin.json) identify Apple M1, macOS 27.2.1, Apple Clang 17.0.0 and rustc 1.96.0-nightly ec818fda3. The [boundary checks](../check23e/checks/) include 51,193,296 comparisons of the paired argument validator against widened endpoints for each trial. The final interval test also passed a grid of 286,561,800 comparisons. C11, C++11, concurrent calls, result lifetimes, capacity and failure preservation passed. Each raw transcript reproduced its ledger in a separate replay directory.

To reproduce the [round audit](../paired_rounds.py) from the fixture-check directory, choose a new output directory. It replays all v3 invariants and compares every reconstructed row with its stored ledger before matching the rounds.

```sh
python3 -B test_paired_rounds.py
python3 -B paired_rounds.py new-audit check19b check23 check23b check23c check23d check23e
```
