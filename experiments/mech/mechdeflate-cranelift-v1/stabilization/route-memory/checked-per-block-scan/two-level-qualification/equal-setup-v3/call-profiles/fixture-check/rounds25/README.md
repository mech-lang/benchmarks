# A shorter loop still lost on the 1 KiB text

Keep the original layout and reads. On the M1 neither [configuration change](../BUILD-25.md) beat the unchanged-code control on both levels and lifetimes. The Level 12 distribution change fixture lost under both lifetimes with either alternative layout. The Level 6 lookup trial gained no 1 KiB wins.

| Build | Level 6 reuse | Level 6 fresh | Level 12 reuse | Level 12 fresh | Both rules out of 324 |
|---|---:|---:|---:|---:|---:|
| Default 17 | 49 | 58 | 3 | 7 | 117 |
| Tuned 17 | 72 | 81 | 76 | 81 | 309 |
| [Same objects, extra range proofs](../check25-ranges/m1/raw.txt) | 71 | 81 | 76 | 81 | 308 |
| [Remove one layout](../check25-unlaid/m1/raw.txt) | 72 | 81 | 75 | 80 | 308 |
| [Put loop before exit](../check25-exit/m1/raw.txt) | 72 | 81 | 75 | 80 | 307 |
| [Immutable reads and ARM64 options](../check25-lookup/m1/raw.txt) | 70 | 81 | 76 | 81 | 308 |

The four fixture columns use the original v3 score out of 81. The final column requires that score and the median of signed within-round differences to pass. [Counts](counts.csv) and [every round decision](paired.csv) include controls. These were fixture trials only. The [last complete run](../../../history-workers/comparison-17/findings.md) scored 12/12 on Silesia at both levels and both lifetimes with tuned settings.

## What changed

All times below are median elapsed microseconds per call for Mech / libdeflate. Natural and Reymont share the same input bytes at 1 KiB. Each still counts in the published inventory.

| Fixture | Same objects | Remove layout | Loop before exit | Read settings |
|---|---:|---:|---:|---:|
| Level 12 natural 1 KiB reuse | 56.70 / 55.83 | 57.78 / 56.16 | 57.09 / 56.06 | 56.78 / 56.42 |
| Level 12 Reymont 1 KiB reuse | 57.02 / 55.74 | 57.85 / 56.29 | 56.97 / 56.06 | 57.30 / 56.09 |
| Level 12 distribution change 16 KiB reuse | 469.44 / 481.17 | 502.88 / 495.04 | 489.10 / 482.27 | 462.21 / 489.04 |
| Level 12 distribution change 16 KiB fresh | 486.31 / 496.94 | 519.25 / 502.81 | 500.25 / 493.33 | 488.08 / 502.69 |
| Level 6 natural 1 KiB reuse | 13.01 / 10.18 | 12.96 / 10.10 | 12.73 / 9.98 | 12.86 / 9.96 |
| Level 6 Reymont 1 KiB reuse | 12.77 / 10.13 | 12.85 / 10.03 | 13.11 / 10.17 | 12.91 / 10.12 |

Removing the loop jump changed the two Level 12 Mech times by +0.39 and −0.06 µs from the control. Keeping that level unchanged in the read trial moved them by +0.08 and +0.28 µs. Both layout changes also turned a pass into a loss on 16 KiB distribution change, where the new exit layout took five of twelve rounds under each policy. Dropping the original layout cost more than moving the loop.

The two extra v3 misses for the lookup trial were the held-out 32,767-byte window and the 16 KiB natural prefix at Level 6 with reuse. Both passed the paired test, winning seven and nine rounds. The unchanged control lost the 8 KiB natural prefix that tuned 17 passed on v3. [Five disagreements](disagreements.csv) include the tuned reference. At Level 6, alternating empty and eight-byte inputs took 22.99–23.89 ns for Mech and 15.18–15.54 ns for C. All trials kept the tuned 17 runtime.

## Reproduction and cost

The [plan and build hashes](https://github.com/mech-lang/benchmarks/commit/8f1b691ad) preceded timing. From the parent directory, run `python3 -B verify25.py` to verify the identity and link inputs, replay each transcript, and compare all derived CSVs byte for byte. There were 1,312 new rows including four controls per build. The [complete deltas](../results25/all.csv) retain time increases as well as decreases. Relative to tuned 17, Mech was slower on 188, 187, 172 and 173 rows respectively. C was slower on 149, 162, 172 and 163.

The machine ran macOS 27.2.1, rustc 1.96.0-nightly (ec818fda3) and Apple clang 17.0.0. Mech used up to four threads at Level 6 and one at Level 12. C used one. Each cell shows total elapsed / process CPU seconds including workers, for 129,480 calls across both levels. [Exact totals](../results25/totals.csv) also cover the two historical builds.

| Trial | Mech reuse | C reuse | Mech fresh | C fresh |
|---|---:|---:|---:|---:|
| Same objects | 5.309 / 5.317 | 7.748 / 7.746 | 5.340 / 5.348 | 8.308 / 8.304 |
| Remove layout | 5.402 / 5.410 | 7.760 / 7.757 | 5.434 / 5.442 | 8.301 / 8.299 |
| Loop before exit | 5.301 / 5.311 | 7.763 / 7.759 | 5.336 / 5.345 | 8.310 / 8.305 |
| Read settings | 5.302 / 5.311 | 7.758 / 7.753 | 5.339 / 5.346 | 8.311 / 8.307 |

The measured builds changed zero compiler, runtime, Mech source and consumer lines. Benchmark additions were 136 lines for layout generation, 60 for six tests and 49 for replay checks. The separate untimed trace patch changed five logging conditions. Both refused builds and their diagnostics are preserved with the plan.
