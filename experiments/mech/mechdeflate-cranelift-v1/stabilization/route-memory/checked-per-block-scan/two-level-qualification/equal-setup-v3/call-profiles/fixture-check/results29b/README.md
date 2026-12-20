# The two-owner lease moved a short-input slowdown to a different pair

The published medians gave [29b](../BUILD-29b.md) **79/81 at Level 6 and 78/81 at Level 12 with reuse**. The Level 6 empty comparison won two of twelve rounds. Requiring both measures gives 78/81 at both levels. Both fresh groups passed all 81 fixtures. The [counts](counts.csv) cover both default and tuned reference builds. This M1 diagnostic does not replace the [full reference](../../../history-workers/comparison-28/findings.md).

## What the fixture score missed

Relative to [29](../results29/README.md), the Level 6 eight-byte input with a prefix recovered all twelve rounds. The originally slow one-byte inputs and four through seven bytes without a prefix in [24g](../rounds24f/README.md) no longer took 30 ns. But eight bytes with a three-byte prefix rose to 28.16–28.24 ns in [both orders](../short24/results29b/ledger.csv) at both exact and spare capacity. The other 268 reused observations stayed at or below 15.87 ns. The shift can occur outside the named fixtures. Both panels used exactly the same packet digests.

Across the wider panel, the median Mech / C ratio with reuse was 0.98. Both measures favored Mech on 156 of 272 observations, up from 119. Mech took longer on 12, C on 76. [All short changes](short.csv) include 272 fresh calls as separate comparisons. The [short totals](../short24/results29b/totals.csv) cover 1,671,168 measured calls per role, all single threaded. Reused Mech took 24.737 ms elapsed and 25.835 ms process CPU.

## Losses and changes

Each row shows a miss in either score or a changed fixture decision. All used reused contexts. Time is median ns per call.

| Level | Case | Mech | C | Median paired difference | Mech round wins |
|---|---|---:|---:|---:|---:|
| 6 | Empty | 38.66 | 39.10 | +3.13 | 2 |
| 12 | Empty | 18.11 | 17.25 | +1.38 | 2 |
| 6 | Eight literals with prefix | 14.65 | 15.14 | −0.49 | 12 |
| 6 | Reymont 1 KiB | 12,172.03 | 9,765.45 | +2,496.65 | 0 |
| 6 | Natural 1 KiB | 12,133.08 | 9,800.40 | +2,373.65 | 0 |
| 12 | Reymont 1 KiB | 55,665.98 | 52,651.87 | +2,898.52 | 0 |
| 12 | Natural 1 KiB | 55,480.52 | 52,591.40 | +2,899.21 | 0 |

The Level 6 alternating control won all twelve reused rounds at 14.16 / 14.32 ns. Mech slowed on 218/324 fixture comparisons versus 29 and C on 151. Relative to tuned 28 the counts were 24 and 72. [All times and changes](changes.csv) retain both peers, fresh and reused, CPU, threads and round counts. The program objects and C peer were unchanged. The two longer Level 12 losses cannot be assigned to lease overhead from these timings.

## Reproduction

The [pin](../check29b/pin.json) and [plan](../BUILD-29b.md) preceded timing in 0dd2033a2. The Apple M1 ran macOS 27.2.1 with Apple clang 17 and rustc 1.96.0-nightly. All [423 native tests](../check29b/checks/native.log) and [external checks](../check29b/checks/) passed. Relative to f8ee48d4e1 the full patch adds 259 and removes 127 runtime lines, adds 333 and removes 114 wrapper lines, and adds 93 test lines. Code generation and Mech sources were unchanged. The custom ownership code would need safety review.

From the parent directory run `python3 -B compare_leaf.py 29b check29`. Replays of the [fixture](../check29b/m1/raw.txt) and [short](../short24/raw29b/) transcripts matched the ledgers. [Totals](totals.csv) include 129,480 fixture and control calls per role. Reused Mech took 5.069 elapsed / 5.078 process CPU seconds and fresh took 5.106 / 5.115, with up to four threads. Single-threaded C took 7.463 / 7.464 and 8.003 / 8.004 respectively.
