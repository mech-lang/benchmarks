# Level 6 packed match history and precomputed match codes on Apple M1

The candidate packs the match key and position together and separates the
scan from token writes. The tally and writer reuse the length recipe and
distance class in each match token.
The frozen build won **81/81 fixtures** in both traversals. Its compressed
streams matched the preceding selected build on all 81.
The mixed fixture went from 0.3742× to 0.3450× libdeflate's time.

Mech won **12/12 Silesia files** in both traversals. The sums of per-file
mean direction medians were **1.068877 s for Mech** and
**1.885347 s for libdeflate**. Mech used 43.31% less time and wrote 17.61%
more bytes across the corpus.
x-ray was the closest file at 0.8682× libdeflate's time.
The preceding selected build took 1.3422×.
All 24 holdout streams inflated successfully and matched the rebuilt
workers. Each file had six timed pairs per traversal.

| File | Mech ms | libdeflate ms | Forward ratio | Reverse ratio | Mech bytes | libdeflate bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| dickens | 69.948 | 140.967 | 0.4969× | 0.4956× | 4,578,573 | 3,859,436 |
| mozilla | 280.639 | 465.174 | 0.6037× | 0.5989× | 21,203,418 | 18,805,391 |
| mr | 51.247 | 99.773 | 0.5125× | 0.5147× | 3,978,448 | 3,648,644 |
| nci | 71.261 | 148.755 | 0.4784× | 0.4796× | 4,422,451 | 3,091,741 |
| ooffice | 46.284 | 72.175 | 0.6411× | 0.6408× | 3,415,405 | 3,072,378 |
| osdb | 47.587 | 78.370 | 0.6068× | 0.6099× | 4,184,153 | 3,660,266 |
| reymont | 34.698 | 81.356 | 0.4281× | 0.4259× | 2,473,401 | 1,876,257 |
| samba | 88.290 | 162.615 | 0.5427× | 0.5427× | 6,398,277 | 5,337,149 |
| sao | 45.328 | 102.831 | 0.4406× | 0.4415× | 6,219,756 | 5,335,405 |
| webster | 247.230 | 421.527 | 0.5853× | 0.5885× | 15,099,986 | 12,140,474 |
| x-ray | 70.645 | 81.905 | 0.8631× | 0.8734× | 6,425,300 | 5,998,438 |
| xml | 15.720 | 29.900 | 0.5320× | 0.5289× | 999,651 | 684,405 |

[Fixture screen and candidate choice](selection.json) · [Raw screen timings](screen-observations.json.gz)

[Raw holdout timings and streams](observations.json.gz) · [Holdout summary](summary.json) · [Raw fixture timings and streams](fixture-observations.json.gz) · [Fixture summary](fixture-summary.json) · [Preceding selected build](../silesia-holdout-4/README.md)

## Replay

Use the pinned Mech CLI and libdeflate objects. Place `candidate.mec` and
`compiler.mcfg` at `libraries/mechdeflate/level6.mec` and
`libraries/mechdeflate/level6.mcfg` in a checkout at the pinned compiler
revision. Use the fixture builder and existing schedules. Rebuilding from
saved canonical bytecode produced the same Cranelift object. The replayed
workers matched the measured executable sections, all 243 fixture streams,
and all 24 holdout streams.
[Source](candidate.mec) · [Compiler settings](compiler.mcfg) · [Build identities](build-pins.json) · [Fixture replay](../fixture-parity/README.md)
