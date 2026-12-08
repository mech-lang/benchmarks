# Level 6 packed reads and history indexing on the M1

The packed-read change uses a proved unit axis to load contiguous bytes
and uses the existing source-window proof to reuse the source bounds.
The previous and updated compiler ran identical canonical bytecode with
the same saved profile. The updated worker reproduced the previous
worker's 81 raw DEFLATE streams. An independent zlib decoder checked
each stream, the destination prefix, and the full decompressed input.
Separate checked-read witnesses covered valid reads and bounds errors
on dynamically shaped inputs, one-row inputs, and short windows.

| Full fixture run | Previous | Updated |
| --- | ---: | ---: |
| Faster than libdeflate in both traversals | 61 / 81 | 61 / 81 |
| Byte-identical to libdeflate or smaller | 81 / 81 | 81 / 81 |
| Byte-identical streams | 77 | 77 |
| Smaller streams | 4 | 4 |
| Total output bytes | 2,555,266 | 2,555,266 |

Libdeflate produced 2,555,922 bytes across the same inputs. The 1 MiB
natural-text case took a median of 24.56 and 24.58 ms in the updated
forward and reverse traversals. The previous worker took 24.96 and
24.97 ms. Libdeflate took 12.81 and 12.82 ms. The paired ratio improved
by 1.58%, from 1.9434× to 1.9127× libdeflate time.

Four separate discovery trials reproduced all 81 incumbent streams.
The 1 MiB focused timings used three cycles of all six actor orders in
each direction. Each row compares actors timed in the same blocks.

| Trial | Incumbent time over libdeflate | Trial time over libdeflate |
| --- | ---: | ---: |
| Four-byte bucket fingerprints | 1.9392× | 2.8413× |
| Batched insertions in skipped matches | 1.9065× | 1.9648× |
| Fifth-byte index with exact bucket rank | 1.9251× | 2.4977× |
| Paired predecessor links | 1.9174× | 2.4916× |

A diagnostic build of the pinned C reference reproduced its observed
output on six regular fixtures. On the 1 MiB natural-text case it
counted 3,538,592 tail probes. The first four bytes matched in
3,515,983 and the first five matched in 1,844,290. The separate
five-byte index added enough bookkeeping to outweigh the skipped
probes. All focused losses and per-block times are retained.

Silesia qualification is pending the full fixture speed gate.

## Replay

Use the compiler revision documented in the preceding
[search-window comparison](../row-geometry-trial/search-window/README.md)
with this directory's compiler patch. To regenerate bytecode from source,
also apply the preceding [row-shape patch](../row-geometry-trial/compiler.patch)
and use its saved planner. The compiler was built with Cranelift and
`standard_compiler,u8,u16,u32,u64,mika` using
`nightly-2026-03-03`, with the release `mech-math` package built at
optimization level 1 with 64 code generation units. The output worker is
built from the canonical bytecode with the profile in this directory.

```sh
gzip -dc packed-read-baseline.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
```

Link the emitted object with the pinned fixture host and allocator from
the [fixture method](../../fixture-parity/README.md). Rebuilding the
native object from the saved bytecode and linking a second worker
reproduced both file hashes exactly.

[All block observations and decoded stream hashes](observations.json.gz) ·
[Strict counts and losses](summary.json) · [Build and replay identities](build-pins.json) ·
[Reference probe counts](counts.json) · [Checked-read results](verified.json)
