# Profile-guided block placement in the Level 6 parser

Cranelift uses the saved M1 instruction samples to put frequently
executed successors together during machine code emission. It checks
the exact lowered function identity and validates the block permutation
before using the placement. Register allocation and checked parser
logic come from the original compilation. The compiler rejected an
outdated lowered identity and a duplicate block index.

The five-file screen used all six actor orders in each direction.
The candidate took 1.711940 s with a paired
Mech time of 1.736190 s and a pinned libdeflate time of
1.249112 s. The candidate saved
1.40% in the screen.

## Full Apple M1 comparison

The build won 81/81 fixtures in both directions. The closest fixture
was `prefix-natural-1048576` at 0.9867× libdeflate's time in the
forward direction. Every fixture reproduced the qualified stream
and destination prefix. Of those, 74 matched libdeflate byte for
byte and seven were smaller.

All 12 Silesia streams independently inflated and matched libdeflate
at 67,509,984 combined bytes. The candidate won 0/12 Silesia timings
in both directions and saved 35.102 ms
against paired Mech. The remaining gap to libdeflate is
0.685504 s.

| Traversal | Candidate | Paired Mech | libdeflate | Candidate / libdeflate |
| --- | ---: | ---: | ---: | ---: |
| Forward | 2.561901 s | 2.597016 s | 1.876504 s | 1.3653× |
| Reverse | 2.562209 s | 2.597299 s | 1.876600 s | 1.3653× |
| Pooled | 2.562055 s | 2.597157 s | 1.876552 s | 1.3653× |

The table sums per-file medians. The pooled row averages the two
directions. All six actor orders are represented in each direction.

| Silesia input | Mech ms | libdeflate ms | Time ratio | Compressed bytes per encoder |
| --- | ---: | ---: | ---: | ---: |
| dickens | 172.015 | 141.351 | 1.217× | 3,859,436 |
| mozilla | 654.337 | 465.019 | 1.407× | 18,805,391 |
| mr | 153.995 | 99.789 | 1.543× | 3,648,644 |
| nci | 218.800 | 148.902 | 1.469× | 3,091,741 |
| ooffice | 97.586 | 72.072 | 1.354× | 3,072,378 |
| osdb | 104.315 | 78.264 | 1.333× | 3,660,266 |
| reymont | 104.975 | 81.110 | 1.294× | 1,876,257 |
| samba | 217.512 | 162.927 | 1.335× | 5,337,149 |
| sao | 132.218 | 102.648 | 1.288× | 5,335,405 |
| webster | 525.159 | 416.828 | 1.260× | 12,140,474 |
| x-ray | 141.929 | 78.437 | 1.809× | 5,998,438 |
| xml | 39.213 | 29.206 | 1.343× | 684,405 |

[Summary and per-fixture margins](summary.json) · [All timing blocks and stream checks](observations.json.gz)
· [Previous qualified timing](../scan-region-layout/README.md)

## Build replay

The archive includes the captured Cranelift function, the validated
placement profile, the compiler patch and the source for the replay
driver. Rebuilding the driver in a separate directory at the pinned
vendor revision reproduced the exact compiled region, native object
and worker.

Run the replay with the previous qualified native object and the pinned
fixture link inputs. The replay program accepts a compiler checkout
with `--compiler` or the frozen driver with `--tool`.

```sh
python3 -B replay-package.py new-replay-directory \
  --compiler "$compiler_checkout" --baseline "$frozen_program_object" \
  --host "$fixture_host_object" --runtime "$fixture_runtime_archive" \
  --allocator "$fixture_allocator_object"
```

[Replay script](replay-package.py) · [Rebuild inputs](replay-inputs.tar.gz)
· [Build pins](build-pins.json) · [Replay hashes](replay-hashes.json)
· [Profile validation](placement-validation.json)
