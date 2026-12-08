# Level 6 Silesia holdout on Apple M1

The frozen Mech artifact first reached 81/81 on the fixture suite. This
comparison used the same executable and pinned libdeflate L6 on all 12
Silesia files. The host preloaded inputs, then timed fresh encoder calls
through return of the output. zlib inflated all 24 streams. Each traversal
used one warmup and six timed pairs per file, balanced between actor orders.

Mech won **5/12 in both traversals**. `samba` and `sao` changed winner
between traversals. The sums of the per-file mean direction medians were
**1.971774 s for Mech** and **1.873922 s for libdeflate**. Mech took 5.22%
more time in total and wrote 73,172,249 bytes to libdeflate's 67,509,984
(8.39% more). All timing rows and stream identities are retained.

| File | Mech ms | libdeflate ms | Forward ratio | Reverse ratio |
| --- | ---: | ---: | ---: | ---: |
| dickens | 134.661 | 140.385 | 0.9596× | 0.9548× |
| mozilla | 514.711 | 464.455 | 1.1070× | 1.1128× |
| mr | 96.701 | 99.855 | 0.9673× | 0.9666× |
| nci | 126.705 | 149.108 | 0.8468× | 0.8531× |
| ooffice | 84.558 | 71.926 | 1.1744× | 1.1757× |
| osdb | 80.997 | 78.118 | 1.0374× | 1.0381× |
| reymont | 69.583 | 81.125 | 0.8534× | 0.8548× |
| samba | 161.902 | 162.329 | 0.9967× | 1.0008× |
| sao | 102.650 | 102.666 | 0.9997× | 1.0094× |
| webster | 447.453 | 416.316 | 1.0739× | 1.0756× |
| x-ray | 124.983 | 78.490 | 1.5943× | 1.6004× |
| xml | 26.873 | 29.150 | 0.9195× | 0.9216× |

[Raw timings and stream hashes](observations.json.gz) · [Per-file summary](summary.json) · [Fixture results and rebuild](../fixture-parity/README.md)

## Replay

Build the fixture workers using the pinned compiler and encoder inputs. Pass
the pinned Silesia directory including `corpus.json` to the holdout runner.

```sh
python3 ../fixture-parity/holdout.py /path/to/silesia /tmp/mech-level6-silesia \
  --candidate /tmp/mech-level6-fixture-workers/candidate \
  --libdeflate /tmp/mech-level6-fixture-workers/libdeflate
```
