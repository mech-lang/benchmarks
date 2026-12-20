# Better fixture scores, more slow short inputs

[Check24h](../BUILD-24h.md) passed **77/81 at Level 6 and 78/81 at Level 12 with reuse** on the Apple M1. The fresh scores were both 81/81. The original and paired decisions agreed for all 324 rows. The [broader short panel](../short24/results24h/summary.md) exposed 88 new regressions near 30 ns. Do not promote this build on the strength of the fixture scores.

| Build | Level 6 reuse | Level 6 fresh | Level 12 reuse | Level 12 fresh | Both timing rules out of 324 |
|---|---:|---:|---:|---:|---:|
| Default 17 | 49 | 58 | 3 | 7 | 117 |
| Tuned 17 | 72 | 81 | 76 | 81 | 309 |
| Check24f | 73 | 81 | 77 | 81 | 311 |
| Check24g | 76 | 81 | 77 | 81 | 315 |
| Check24h | 77 | 81 | 78 | 81 | 317 |

The four fixture columns use v3. The last requires a pass both there and in the paired median of signed Mech minus C times. [Full counts](counts.csv) include both methods and the overlapping set. The [last complete run](../../../history-workers/comparison-17/findings.md) still has 12/12 Silesia wins at both levels under both lifetimes with tuned settings. The short-copy builds ran fixtures and controls only.

## What moved

* Both one-byte fixtures recovered. With reuse the Level 6 result was 15.54 / 16.28 ns for Mech / C and the Level 12 result was 15.87 / 16.44 ns. Mech won 11 and 10 rounds respectively. The Level 6 alternating control passed at 15.10 / 15.71 ns.
* The Level 6 4 KiB case gained a pass but won seven rounds in both trials. Mech went from 25.32 to 25.48 µs while C went from 25.30 to 25.50 µs. The result provides no evidence of an improvement in that code.
* Level 6 lost the eight-literal fixture with a prefix at 16.64 / 16.11 ns. Empty calls missed at both levels, by 0.16 and 0.89 ns. Natural and Reymont at 1 KiB still lost twice per level, with identical source bytes. These are the seven misses.
* Relative to tuned 17, Mech slowed on 194 comparisons and C on 214. [Every time and change](../results24h/all.csv) and [every round verdict](paired.csv) include both fresh and reused setup. The [raw fixture measurements](../check24h/m1/raw.txt) are preserved.

## Short-copy control

The 40 slow reuse cases on check24g fell from a median 30.13 to 15.71 ns. All 88 measurements with one to three bytes in both spans, or an empty input and two or three prefix bytes, rose to 29.58–32.59 ns. The other 184 were at most 17.25 ns. This split repeated in both directions, at exact and spare capacity, on both levels. Changing the copy sequence moved the slowdown to other pairs of lengths. No single input length accounts for it.

Mech slowed on 195 of 272 reused comparisons and 157 of 272 fresh comparisons. C slowed on 229 and 139. The reused Mech elapsed sum rose from 30.24 to 35.21 ms and total CPU from 31.49 to 36.50 ms over 1,671,168 single-threaded calls. The [panel changes](../short24/results24h/changes.csv) include deltas against check24g for each observation. See [exact times and scores](../short24/results24h/ledger.csv), [raw records](../short24/raw24h/) and [all CPU totals](../short24/results24h/totals.csv).

## Fixture CPU and checks

For each role over 129,480 timed calls including controls, Mech used 5.308 s elapsed / 5.317 s process CPU reused and 5.335 / 5.344 s fresh. C used 7.796 / 7.793 s reused and 8.338 / 8.334 s fresh. Mech used up to four threads at Level 6 and one at Level 12. C used one. [The totals](../results24h/totals.csv) cover every build.

The [414 selected native tests](../check24h/checks/native.log) passed including guarded unaligned copies. The [other tests](../check24h/checks/) cover leases, concurrency, resource denial, old and new headers, and C and C++ callers. [Source counts](builds.csv) include 12 added and 12 removed runtime lines plus 22 new test lines over check24g. No code generation, program, settings, header or caller change. The manual ownership changes still require review.

The [pre-timing commit](https://github.com/mech-lang/benchmarks/commit/2b2e3c0bb) pins the executable, archive, inputs, Apple M1 running macOS 27.2.1 and toolchain. Run `python3 -B verify24h.py | cmp - rounds24h/builds.csv` in the fixture-check directory to replay both raw panels and the four fixture trials in fresh folders. Generate the short changes from short24 with `python3 -B deltas.py results check24g results24h check24h NEW.csv`.
