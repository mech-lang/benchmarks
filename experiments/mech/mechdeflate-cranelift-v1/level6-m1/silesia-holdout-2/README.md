# Level 6 Silesia holdout on Apple M1

The frozen candidate won all 81 fixtures in both traversals before this
holdout run. The same workers compressed all 12 files. One warmup and six
balanced timed pairs preceded the per-file calculation in each traversal.
The encoder call used preloaded input. zlib inflated all 24 output streams.

Mech won **10/12 in both traversals**. The summed per-file mean direction
medians were **1.799661 s for Mech** and
**1.873807 s for libdeflate**. Mech used 3.96% less time
and wrote 9.49% more bytes overall. Both `ooffice` and `x-ray`
were slower in both traversals. The preceding frozen candidate won 5/12 and
used 1.971774 s in its separate holdout run.

| File | Mech ms | libdeflate ms | Forward ratio | Reverse ratio | Mech bytes | libdeflate bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| dickens | 124.388 | 140.211 | 0.8864× | 0.8872× | 4,190,463 | 3,859,436 |
| mozilla | 460.317 | 464.195 | 0.9931× | 0.9921× | 20,430,192 | 18,805,391 |
| mr | 90.287 | 99.519 | 0.9069× | 0.9066× | 3,783,764 | 3,648,644 |
| nci | 115.545 | 148.886 | 0.7752× | 0.7775× | 3,915,562 | 3,091,741 |
| ooffice | 77.158 | 71.977 | 1.0710× | 1.0723× | 3,275,594 | 3,072,378 |
| osdb | 73.963 | 78.344 | 0.9425× | 0.9455× | 3,809,665 | 3,660,266 |
| reymont | 63.250 | 80.888 | 0.7802× | 0.7832× | 2,202,473 | 1,876,257 |
| samba | 147.174 | 162.621 | 0.9058× | 0.9037× | 5,955,182 | 5,337,149 |
| sao | 94.240 | 102.653 | 0.9187× | 0.9259× | 5,619,203 | 5,335,405 |
| webster | 411.531 | 416.798 | 0.9866× | 0.9872× | 13,612,114 | 12,140,474 |
| x-ray | 117.757 | 78.563 | 1.4987× | 1.5014× | 6,266,740 | 5,998,438 |
| xml | 24.051 | 29.152 | 0.8267× | 0.8226× | 858,673 | 684,405 |

[Raw timings and stream hashes](observations.json.gz) · [Per-file summary](summary.json) · [Fixture results and rebuild](../fixture-parity/README.md) · [Previous holdout](../silesia-holdout/README.md)

## Replay

Build the fixture workers using the pinned compiler and encoder inputs. Pass
the pinned Silesia directory including `corpus.json` to the holdout runner.

```sh
python3 ../fixture-parity/holdout.py /path/to/silesia /tmp/mech-level6-silesia \
  --candidate /tmp/mech-level6-fixture-workers/candidate \
  --libdeflate /tmp/mech-level6-fixture-workers/libdeflate
```
