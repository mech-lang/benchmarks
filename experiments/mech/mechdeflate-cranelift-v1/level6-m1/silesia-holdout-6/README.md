# Level 6 match scan with separate token writes on Apple M1

The candidate separates the match scan from token writes and batches overlapping
reads when refilling the history table. The frozen build won **81/81 fixtures** in
both traversals. Its compressed streams matched the preceding build on all 81.
The mixed fixture went from 0.3742× to
0.3404× libdeflate's time.

Mech won **11/12 Silesia files** in both traversals. The sums of per-file
mean direction medians were **1.227778 s for Mech** and
**1.903836 s for libdeflate**. Mech used
35.51% less time and wrote
17.61% more bytes across the corpus.
The sole loss was x-ray at 1.3703×, versus
1.3422× in the preceding selected build.
The existing candidate remains selected. All 24 holdout streams inflated
successfully. Each file had six timed pairs per traversal.

| File | Mech ms | libdeflate ms | Forward ratio | Reverse ratio | Mech bytes | libdeflate bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| dickens | 73.477 | 149.056 | 0.4950× | 0.4922× | 4,578,573 | 3,859,436 |
| mozilla | 340.570 | 485.521 | 0.7071× | 0.7324× | 21,203,418 | 18,805,391 |
| mr | 57.925 | 99.868 | 0.5766× | 0.5815× | 3,978,448 | 3,648,644 |
| nci | 72.677 | 149.084 | 0.4868× | 0.4879× | 4,422,451 | 3,091,741 |
| ooffice | 61.743 | 71.964 | 0.8569× | 0.8565× | 3,415,405 | 3,072,378 |
| osdb | 57.088 | 78.121 | 0.7274× | 0.7324× | 4,184,153 | 3,660,266 |
| reymont | 34.836 | 81.049 | 0.4275× | 0.4293× | 2,473,401 | 1,876,257 |
| samba | 97.419 | 162.456 | 0.5939× | 0.5992× | 6,398,277 | 5,337,149 |
| sao | 51.997 | 102.645 | 0.5064× | 0.5071× | 6,219,756 | 5,335,405 |
| webster | 256.333 | 416.224 | 0.6187× | 0.6141× | 15,099,986 | 12,140,474 |
| x-ray | 107.834 | 78.690 | 1.3744× | 1.3661× | 6,425,300 | 5,998,438 |
| xml | 15.879 | 29.159 | 0.5432× | 0.5455× | 999,651 | 684,405 |

[Raw holdout timings and streams](observations.json.gz) · [Holdout summary](summary.json) · [Raw fixture timings and streams](fixture-observations.json.gz) · [Fixture summary](fixture-summary.json) · [Selected build](../silesia-holdout-4/README.md)

## Replay

Use the pinned Mech CLI and libdeflate objects. Place `candidate.mec` and
`compiler.mcfg` at `libraries/mechdeflate/level6.mec` and
`libraries/mechdeflate/level6.mcfg` in a checkout at the pinned compiler
revision. Use the fixture builder and existing schedules. Rebuilding from
saved canonical bytecode produced the same Cranelift object. The replayed
workers matched the measured executable sections and all 243 fixture streams.
[Source](candidate.mec) · [Compiler settings](compiler.mcfg) · [Build identities](build-pins.json) · [Fixture replay](../fixture-parity/README.md)
