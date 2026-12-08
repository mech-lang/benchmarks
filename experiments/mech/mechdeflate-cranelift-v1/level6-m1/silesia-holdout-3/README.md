# Level 6 Silesia holdout on Apple M1

The same frozen candidate won all 81 fixtures in both traversals before
this holdout. Each traversal used one warmup and six timed pairs per
file, balanced between actor orders. The workers timed encoder calls on
preloaded input. zlib inflated all 24 streams.

Mech won **11/12 in both traversals**. The summed per-file mean direction
medians were **1.480815 s for Mech** and
**1.997291 s for libdeflate**. Mech used 25.86% less time
and wrote 16.73% more bytes overall. The remaining miss was `x-ray`.
`ooffice` won both traversals. The previous frozen candidate won 10/12 in its
separate holdout comparison.

| File | Mech ms | libdeflate ms | Forward ratio | Reverse ratio | Mech bytes | libdeflate bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| dickens | 78.472 | 145.598 | 0.5392× | 0.5390× | 4,578,573 | 3,859,436 |
| mozilla | 399.009 | 484.126 | 0.8353× | 0.8267× | 21,199,716 | 18,805,391 |
| mr | 69.916 | 108.773 | 0.6351× | 0.6446× | 3,978,448 | 3,648,644 |
| nci | 84.244 | 160.532 | 0.5257× | 0.5274× | 4,422,451 | 3,091,741 |
| ooffice | 73.022 | 77.589 | 0.9354× | 0.9382× | 3,415,405 | 3,072,378 |
| osdb | 67.939 | 84.081 | 0.8032× | 0.8108× | 4,133,032 | 3,660,266 |
| reymont | 40.066 | 84.967 | 0.4728× | 0.4713× | 2,473,401 | 1,876,257 |
| samba | 118.984 | 174.862 | 0.7005× | 0.6765× | 6,394,991 | 5,337,149 |
| sao | 100.809 | 110.843 | 0.9108× | 0.9105× | 5,688,166 | 5,335,405 |
| webster | 299.186 | 450.254 | 0.6553× | 0.6643× | 15,099,986 | 12,140,474 |
| x-ray | 130.443 | 84.164 | 1.5458× | 1.5484× | 6,421,992 | 5,998,438 |
| xml | 18.725 | 31.501 | 0.5966× | 0.5921× | 999,651 | 684,405 |

[Raw timings and stream hashes](observations.json.gz) · [Per-file summary](summary.json) · [Fixture results and rebuild](../fixture-parity/README.md) · [Previous holdout](../silesia-holdout-2/README.md)

## Replay

Build the fixture workers using the pinned compiler and encoder inputs. Pass
the pinned Silesia directory including `corpus.json` to the holdout runner.

```sh
python3 ../fixture-parity/holdout.py /path/to/silesia /tmp/mech-level6-silesia \
  --candidate /tmp/mech-level6-fixture-workers/candidate \
  --libdeflate /tmp/mech-level6-fixture-workers/libdeflate
```
