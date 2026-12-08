# Level 6 adaptive parsing on Apple M1

The selected worker won **65 of 81 fixtures in both timing orders**
and retained all 65 wins from the previous qualifying run. The paired
incumbent won 64 forward and 65 in reverse in this comparison.
The selected worker won the 8 KiB natural text fixture in both orders.
Across the 16 longstanding losses, its paired runtime was **24.38%
lower** than the incumbent's. [All full and focused results](summary.json)

The selected build passed all 81 size checks. Seventy-four streams
matched libdeflate byte for byte and seven were smaller. Mech produced
2,555,263 compressed bytes versus 2,555,922 for libdeflate. Independent
inflation reproduced every input, and every destination prefix was preserved.
[Timing blocks and verification records](observations.json.gz)

| Fixture | Selected Mech time forward / reverse | libdeflate time forward / reverse | Selected paired time over libdeflate forward / reverse |
| --- | ---: | ---: | ---: |
| 8 KiB natural text | 55.15 / 55.24 µs | 60.37 / 61.17 µs | 0.9736× / 0.9305× |
| 16 KiB Reymont | 166.17 / 165.70 µs | 163.90 / 164.13 µs | 1.0082× / 1.0039× |
| 16 KiB natural text | 166.07 / 166.02 µs | 163.05 / 164.45 µs | 1.0161× / 1.0082× |
| 1 MiB natural text | 13.948 / 13.956 ms | 12.963 / 12.861 ms | 1.0770× / 1.0899× |

Absolute times are per-worker medians. Relative times use the paired
timing blocks. The 1 MiB paired ratio went from 1.310× to 1.083×.
Reymont at 16 KiB is the closest remaining loss. Each traversal used
three cycles of all six actor orders after warmup. Silesia is the holdout.
[Per-fixture medians and ratios](summary.json)

## Parser changes

Both indexed parsers now scan up to the earliest position where the
match floor or block split can change. Each observation consumes at
least one byte, so a split check can wait until that position. The
match loop writes into a pre-sized token row and the writer uses the
number of filled entries. The selected build computes the distance
symbol directly from the selected distance.
[Trial sources](trial-sources.json.gz)

The original Huffman sorter reserved 32 slots for high-frequency
symbols. Two valid inputs shorter than 10,000 bytes exceeded that
capacity. The replacement stores high-frequency keys at the end of the
288-key region and fills low-frequency keys from the front. The full
alphabet fits in the shared row.

Sparse inputs whose leading and trailing samples occupy disjoint byte
bands now use the adaptive parser. All 36 constructed boundary
streams matched libdeflate, including 24 that split into multiple
blocks. The selected worker also passed 135 generated checks, 57
sliding-window checks, 28 ending-word checks, and nine checks around
the 1 MiB index limit. [Regression inputs and replay checks](observations.json.gz)

CPU samples from the preceding indexed-token build placed 962 of 1,543
leaf samples in the generated scan phase on the 8 KiB fixture and
1,123 of 1,540 on the 16 KiB fixture. The 1 MiB scan phase accounted
for 1,142 of 1,539 leaf samples.
[Raw samples and symbol attribution](observations.json.gz)

## Replay

The archived bytecode reproduced the selected native object, linked
worker, and all 81 stream records byte for byte using the pinned
compiler, settings, and linker inputs.
[Build identities](build-pins.json) · [Linker recipe](../medium-block-trials/README.md)

```sh
gzip -dc adaptive-indexed-arithmetic-slot.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
```

[Selected bytecode](adaptive-indexed-arithmetic-slot.mecb.gz) · [Compiler settings](compiler.mcfg) · [Wider-window candidate](sliding-row-indexed-row.mecb.gz)
