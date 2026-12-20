# The empty-call shift did not repeat in either order

The full tuned Level 6 empty comparison took 50.70 / 36.91 ns per call for Mech / C. It missed the 50 ns requirement for Mech. In the [original raw batches](../../results/m1-native28/raw.txt), Mech took 77.64–79.59 ns for rounds 0–5 and 22.05–23.76 ns for rounds 6–11. C took 36.46–38.25 ns for rounds 0–6 and 13.35–13.75 ns for rounds 7–11. The shift happened within one case. Neither the trigger nor the processor state is recorded.

[Both follow-up orders](PLAN.md) kept the original binaries and all 16 short records, including both alternating controls. The full score and all original rounds remain unchanged. Times below are v3 medians for Mech / C.

| Configuration and input | Full run | Forward | Reverse |
|---|---:|---:|---:|
| Tuned Level 6 empty, reuse, ns | 50.70 / 36.91 | 22.30 / 13.55 | 22.87 / 13.83 |
| Tuned Level 12 empty, reuse, ns | 22.99 / 13.71 | 22.71 / 13.39 | 22.50 / 13.83 |
| Tuned Level 6 alternating, reuse, ns | 22.87 / 14.81 | 23.68 / 15.22 | 23.72 / 15.22 |
| Default Level 6 empty, reuse, ns | 332.44 / 15.54 | 147.91 / 14.04 | 145.87 / 13.71 |
| Default Level 12 empty, reuse, ns | 270.87 / 14.28 | 136.88 / 13.43 | 141.40 / 13.96 |
| Default Level 12 high entropy 32 bytes, fresh, µs | 29.72 / 29.10 | 17.77 / 22.54 | 17.41 / 22.44 |

In both repeats all nine relevant tuned short cases stayed below 50 ns. The largest medians were 25.35 ns forward and 25.03 ns reverse. Mech lost all nine to C in all three observations. Tuned Level 6 alternating lengths cost 0.9% and 1.9% more than the mean of the two fixed lengths in the repeats. The full run's unusually expensive empty call pulled that ratio down to 0.609. Default took 2.688 and 2.707 times its fixed-length mean in the repeats.

In the original default fresh 32-byte Level 12 case Mech won eight of twelve rounds but lost by separate medians. Both repeats favored Mech in all twelve rounds. This casts doubt on the repeatability of the extra loss. It still counts against the full default score.

The [plan and script](https://github.com/mech-lang/benchmarks/commit/1b55da1bd) preceded this check. [Raw results](raw/) replayed twice to identical [case summaries](results/cases.csv), [4,608 individual batches](results/rounds.csv) and [elapsed and process CPU totals with thread counts](results/totals.csv). The totals cover only the same 16 records in each run.
