# Level 6 Silesia holdout on Apple M1

The same frozen candidate won all 81 fixtures in both traversals before
this holdout. Each traversal used one warmup and six timed pairs per
file, balanced between actor orders. The workers timed encoder calls on
preloaded input. zlib inflated all 24 streams.

Mech won **11/12 in both traversals**. The summed per-file mean direction
medians were **1.224029 s for Mech** and
**1.874592 s for libdeflate**. Mech used 34.70% less time
and wrote 17.61% more bytes overall. The remaining miss was `x-ray`.
Its pooled ratio was 1.3422×, down from 1.5471× in the prior
comparison.

| File | Mech ms | libdeflate ms | Forward ratio | Reverse ratio | Mech bytes | libdeflate bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| dickens | 73.004 | 140.321 | 0.5191× | 0.5204× | 4,578,573 | 3,859,436 |
| mozilla | 328.981 | 464.846 | 0.7086× | 0.7075× | 21,203,418 | 18,805,391 |
| mr | 59.857 | 99.681 | 0.5997× | 0.6009× | 3,978,448 | 3,648,644 |
| nci | 73.102 | 148.787 | 0.4908× | 0.4916× | 4,422,451 | 3,091,741 |
| ooffice | 61.176 | 72.157 | 0.8495× | 0.8405× | 3,415,405 | 3,072,378 |
| osdb | 57.054 | 78.404 | 0.7296× | 0.7251× | 4,184,153 | 3,660,266 |
| reymont | 36.902 | 81.120 | 0.4541× | 0.4555× | 2,473,401 | 1,876,257 |
| samba | 97.657 | 162.731 | 0.6003× | 0.5989× | 6,398,277 | 5,337,149 |
| sao | 51.795 | 102.521 | 0.5045× | 0.5056× | 6,219,756 | 5,335,405 |
| webster | 262.945 | 416.481 | 0.6300× | 0.6371× | 15,099,986 | 12,140,474 |
| x-ray | 105.375 | 78.421 | 1.3421× | 1.3424× | 6,425,300 | 5,998,438 |
| xml | 16.181 | 29.120 | 0.5556× | 0.5549× | 999,651 | 684,405 |

[Raw timings and stream hashes](observations.json.gz) · [Per-file summary](summary.json) · [Fixture results and rebuild](../fixture-parity/README.md) · [Previous holdout](../silesia-holdout-3/README.md)

## Replay

Place `candidate.mec` and `compiler.mcfg` at
`libraries/mechdeflate/level6.mec` and `libraries/mechdeflate/level6.mcfg`
in a checkout at the pinned compiler revision. Build the fixture workers,
then pass the pinned Silesia directory including `corpus.json` to the holdout
runner. [Source](candidate.mec) · [Compiler settings](compiler.mcfg) · [Build identities](build-pins.json)

```sh
python3 ../fixture-parity/holdout.py /path/to/silesia /tmp/mech-level6-silesia \
  --candidate /tmp/mech-level6-fixture-workers/candidate \
  --libdeflate /tmp/mech-level6-fixture-workers/libdeflate
```
