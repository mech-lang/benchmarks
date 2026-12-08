# Level 6 history refill and sampled matching on Apple M1

The candidate batches overlapping history reads and probes periodically
through unselected runs in sampled blocks. It won **81/81 fixtures** in both
traversals before the independent Silesia holdout. All 81 compressed
fixture streams matched the preceding checkpoint. The mixed fixture
went from 0.3742× to 0.3533× libdeflate's time.

Mech won **11/12 Silesia files** in both traversals. The sums of per-file
mean direction medians were **1.303627 s for Mech** and
**2.020137 s for libdeflate**. Mech used 35.47% less
time and wrote 18.10% more bytes across the corpus. The `x-ray`
ratio was 1.3445× versus 1.3422× in the preceding holdout.
All 24 holdout streams inflated successfully.

| File | Mech ms | libdeflate ms | Forward ratio | Reverse ratio | Mech bytes | libdeflate bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| dickens | 78.517 | 151.843 | 0.5165× | 0.5188× | 4,578,573 | 3,859,436 |
| mozilla | 352.756 | 500.564 | 0.7068× | 0.7144× | 21,210,765 | 18,805,391 |
| mr | 64.193 | 107.685 | 0.5956× | 0.5974× | 3,978,448 | 3,648,644 |
| nci | 77.881 | 159.873 | 0.4882× | 0.4849× | 4,422,451 | 3,091,741 |
| ooffice | 65.908 | 77.584 | 0.8528× | 0.8452× | 3,415,405 | 3,072,378 |
| osdb | 60.732 | 84.506 | 0.7183× | 0.7208× | 4,286,727 | 3,660,266 |
| reymont | 39.456 | 87.186 | 0.4526× | 0.4524× | 2,473,401 | 1,876,257 |
| samba | 104.628 | 174.831 | 0.5970× | 0.5978× | 6,402,241 | 5,337,149 |
| sao | 45.997 | 111.196 | 0.4111× | 0.4170× | 6,433,777 | 5,335,405 |
| webster | 282.260 | 448.688 | 0.6279× | 0.6311× | 15,099,986 | 12,140,474 |
| x-ray | 113.941 | 84.822 | 1.3436× | 1.3454× | 6,425,300 | 5,998,438 |
| xml | 17.358 | 31.359 | 0.5538× | 0.5542× | 999,651 | 684,405 |

[Raw holdout timings and streams](observations.json.gz) · [Holdout summary](summary.json) · [Raw fixture timings and streams](fixture-observations.json.gz) · [Fixture summary](fixture-summary.json) · [Preceding holdout](../silesia-holdout-4/README.md)

## Replay

Use the pinned Mech CLI and libdeflate objects. Place `candidate.mec` and
`compiler.mcfg` at `libraries/mechdeflate/level6.mec` and
`libraries/mechdeflate/level6.mcfg` in a checkout at the pinned compiler
revision. Use the fixture builder and existing schedules. Rebuilding from
saved canonical bytecode produced the same Cranelift object. The
replayed workers matched the measured executable sections and all 243
compressed fixture streams. [Source](candidate.mec) · [Compiler settings](compiler.mcfg) · [Build identities](build-pins.json) · [Fixture replay](../fixture-parity/README.md)
