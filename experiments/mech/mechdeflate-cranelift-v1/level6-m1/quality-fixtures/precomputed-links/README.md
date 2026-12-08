# Level 6 precomputed predecessor links on the M1

The selected build won **63 of 81 fixtures in both timing orders**.
It retained the same winners and took **1.48% less time across the 18
remaining losses**. The existing winners collectively took 1.61%
more time. The ratios are geometric means from the paired run.
The new build reproduced all 81 streams. Seventy-four were
byte-identical to libdeflate and seven were smaller. Mech produced
2,555,263 bytes and libdeflate produced 2,555,922.

| Natural text fixture | Prior Mech median forward / reverse | Selected Mech median forward / reverse | libdeflate median forward / reverse | Selected time over libdeflate |
| --- | ---: | ---: | ---: | ---: |
| 4 KiB | 39.43 / 39.29 µs | 36.20 / 36.19 µs | 26.54 / 26.63 µs | 1.360× |
| 8 KiB | 97.71 / 97.67 µs | 89.52 / 89.76 µs | 61.18 / 61.47 µs | 1.459× |
| 32 KiB | 636.61 / 637.31 µs | 633.14 / 634.31 µs | 354.03 / 353.47 µs | 1.792× |
| 1 MiB | 21.33 / 21.35 ms | 21.24 / 21.25 ms | 12.78 / 12.93 ms | 1.652× |

Each traversal used three cycles of all six actor orders after warmup.
The complete comparison covered all 81 fixtures. Each screen covered
the 18 losses and eight winning controls. Independent inflation checked
the stream and destination prefix for every actor in each run.
[Per-fixture times and counts](summary.json) · [Timing blocks and stream checks](observations.json.gz)

## Building links before parsing

Within a medium block, the forward parser indexes every position
before the next probe, including the bytes covered by matches.
A backward scan can therefore assign the same predecessor to each
position in advance. The forward scan reads the links directly and
updates the existing symbol tallies. It retrieves the ending word's
predecessor from the same index. When that word has no predecessor
that could belong to a candidate, no earlier match can improve the floor.

The model reproduced the original token choices on all eight inputs
in the medium parser's range. Limiting comparisons to starts no newer
than the latest eligible ending reduced modeled comparisons on the
4 KiB and 8 KiB text cases from 1,467 and 4,752 to 948 and 3,160.
That variant ran slower than the selected medium build on both cases.
The selected build also reproduced the reference streams on 135
generated cases and 28 constructed collision and overlap cases.
[Match model](diagnostic/ending-link-cost.py) · [Source generator](prepare-reverse-predecessors.py)

The sliding-window trials precomputed one 16-bit distance per input
position. Appending each distance increased runtime by 11.16% across
the losses. Writing into a preallocated row lowered the 1 MiB time
from 1.639× to 1.577× libdeflate time in its paired screen. That
variant took 0.34% more time across the losses. Limiting the direct
writes to inputs of at least two windows gave 1.606× libdeflate time
at 1 MiB in its screen, with essentially unchanged runtime across
the losses. Median peak resident memory for the two direct-write
variants was 6.31 MiB versus 5.13 MiB for the selected encoder,
measured over six fresh processes per worker on the 1 MiB fixture.
All three variants reproduced the reference on 57 generated
sliding-window inputs and nine cases around the 1 MiB admission cap.
[Sliding-window source generator](prepare-static-window-links.py) · [Memory measurement](measure-static-window-rss.py)

Joining the leading and ending predecessor chains removed more byte
comparisons in the model and increased native runtime. Separating
literal tallying, batching misses, and reading adjacent dictionary
heads together also took more time across the losses. All 13 trials
passed the 81-fixture stream checks, 135 generated cases, and 28
constructed cases.
[Join source generator](prepare-joined-predecessors.py) · [All candidate sources](trial-sources.json.gz)

## Replay

Cranelift rebuilt the selected canonical bytecode to the same native
object and linked worker. Independent inflation on the replay
reproduced the 81 stream records. Silesia remains reserved for the
build that wins on all 81 regular fixtures.
[Build identities](build-pins.json) · [Linker recipe](../medium-block-trials/README.md)

```sh
gzip -dc selected.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
```

[Canonical bytecode](selected.mecb.gz) · [Compiler profile](compiler.mcfg)
