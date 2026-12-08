# Level 6 fixture speed and Silesia compression size on Apple M1

The selected Cranelift build beat pinned libdeflate on **81 of 81 fixtures
in both timing orders**. That restores all 20 wins from the earlier
61-win compression-quality result. Mech produced 2,555,263 bytes versus
2,555,922 for libdeflate. Seventy-four streams were byte-identical and seven
were smaller. All 81 Mech streams matched the previous Mech build, and
independent inflation verified the source bytes and destination prefixes.

| Build | Forward wins | Reverse wins | Wins in both orders |
| --- | ---: | ---: | ---: |
| [Previous qualified build](../large-parser-throughput/README.md) | 81 | 81 | 81 |
| Bounded three-byte dictionary | 76 | 80 | 75 |
| Three-byte dispatch before literal-only encoding | 79 | 80 | 79 |
| Shared census and checked indexed predecessor reads | 81 | 81 | 81 |

The previous qualified build won 81 forward and 80 in reverse as the
incumbent in the selected build's run. The paired geometric mean times
across both orders were 0.2408× libdeflate for the selected build and
0.2423× for the incumbent. The selected build took 2.46% and 2.25% less
time than libdeflate on the 128 KiB natural fixture. The closest win was
the 256 KiB natural fixture at 0.38% less time in the forward order.

The bounded parser tracks a 15-bit dictionary for three-byte matches in
addition to the four-byte search chain. The dispatch reuses the 512-byte
literal census to recognize broad alphabets before literal-only encoding.
The selected build also uses checked word loads in the indexed predecessor
loop. It matched libdeflate byte for byte on 10 of the 11 generated cases,
including below, at and above the 1 MiB cutoff. It produced five fewer
bytes on the remaining case.

Each fixture was measured after warmup in three cycles of all six actor
orders in both traversals. The raw results retain every loss and timing
block. [Per-fixture results](summary.json) · [Raw observations](observations.json.gz)

## Silesia holdout

The selected worker produced streams **byte-identical to libdeflate on
all 12 files**, totaling 67,509,984 bytes. This removes the previous
build's 784,555-byte size deficit. The worker won **0 of 12 timing
comparisons in either order**. The sum of the per-file mean direction
medians was 4.251 s for Mech and
1.874 s for libdeflate, or 2.27× libdeflate's time.

| File | Mech ms | libdeflate ms | Forward time ratio | Reverse time ratio | Compressed bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| dickens | 280.971 | 140.329 | 2.0028× | 2.0000× | 3,859,436 |
| mozilla | 1115.783 | 464.899 | 2.3906× | 2.4003× | 18,805,391 |
| mr | 233.437 | 99.618 | 2.3448× | 2.3422× | 3,648,644 |
| nci | 325.921 | 148.836 | 2.1719× | 2.1913× | 3,091,741 |
| ooffice | 176.828 | 71.976 | 2.4577× | 2.4566× | 3,072,378 |
| osdb | 185.577 | 78.141 | 2.3782× | 2.3723× | 3,660,266 |
| reymont | 153.314 | 81.016 | 1.8930× | 1.8897× | 1,876,257 |
| samba | 353.426 | 162.734 | 2.1713× | 2.1735× | 5,337,149 |
| sao | 229.887 | 102.689 | 2.2376× | 2.2418× | 5,335,405 |
| webster | 861.956 | 416.130 | 2.0711× | 2.0719× | 12,140,474 |
| x-ray | 272.705 | 78.472 | 3.4706× | 3.4798× | 5,998,438 |
| xml | 61.316 | 29.137 | 2.1019× | 2.1060× | 684,405 |


## Replay

Canonical bytecode replay reproduced the native object, linked worker
and all 81 independently checked stream records byte for byte. Both
benchmark suites used the same Cranelift worker through the thin fixture
host. Use the components listed in the build pins and the existing
fixture host recipe.
[Build identities](build-pins.json) · [Fixture preparation and host inputs](../../fixture-parity/README.md)

```sh
gzip -dc short-match-census-index-read.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
clang -arch arm64 -mmacosx-version-min=15.0 -Wl,-dead_strip \
  fixture-host.o fixture-mech.a artifact/program.o mimalloc-2.1.7.o -o worker
```

[Canonical bytecode](short-match-census-index-read.mecb.gz) · [Compiler settings](compiler.mcfg) ·
[Encoder sources and trial scripts](trial-sources.json.gz)
