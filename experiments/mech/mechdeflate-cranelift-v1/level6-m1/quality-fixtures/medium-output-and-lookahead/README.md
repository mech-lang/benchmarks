# Level 6 output and lookahead on the M1

The selected build won **64 of 81 fixtures in both timing orders**.
It retained all 63 prior wins and recovered `prefix-natural-4096`.
That fixture took **1.49% less time forward** and **0.71% less time
in reverse** than libdeflate and produced the same 1,002-byte stream.
The 8 KiB natural text fixture is the closest remaining loss.

| Fixture | Prior Mech median forward / reverse | New Mech median forward / reverse | libdeflate median forward / reverse | Prior → new time over libdeflate |
| --- | ---: | ---: | ---: | ---: |
| `prefix-natural-4096` | 28.16 / 27.88 µs | 26.24 / 26.26 µs | 26.54 / 26.47 µs | 1.056× → 0.989× |
| `prefix-natural-8192` | 67.42 / 67.64 µs | 61.83 / 62.18 µs | 59.76 / 60.39 µs | 1.123× → 1.043× |
| `prefix-natural-1048576` | 19.75 / 19.82 ms | 19.96 / 19.96 ms | 12.90 / 12.92 ms | 1.532× → 1.546× |

The ratios pool paired blocks from both traversals. The 4 KiB and
8 KiB fixtures took 6.36% and 7.09% less Mech time. The geometric
mean reduction across the prior 18 losses was 0.21%. Both 1 KiB
controls won each traversal.

All 81 streams reproduced the prior Mech build, independently
inflated to the input, and preserved the destination prefix.
Seventy-four were byte-identical to libdeflate and seven were smaller.
Mech produced 2,555,263 bytes versus 2,555,922 for libdeflate.
Ten focused comparisons covered the prior losses and eight winning
controls. Each run used three cycles of all six actor orders per
traversal after warmup. The selected build also passed 135 generated
checks and 28 constructed overlap and boundary checks. Silesia
remains the holdout.
[Full and focused results](summary.json) · [Raw timings and stream checks](observations.json.gz)

## Writer and match selection

Each medium match token caches the length code recipe and distance
symbol that the parser already used for counting. The writer emits
one literal and its following match together. It can also join two
literals if the combined width fits. The verified 4 KiB and 8 KiB
streams contained 91 and 198 one-literal gaps, respectively.
[Cached fields](prepare-medium-writer-recipes.py) · [Literal groups](prepare-medium-literal-prefixes.py)

Every successful lookahead match exceeds a floor of the current
match length or one byte less. The defer decision uses that bound
to simplify its length comparison and arithmetic. In the paired
screen against the writer-only build, the lookahead change took
4.68% less time at 4 KiB and 4.47% less time at 8 KiB.
[Lookahead changes](prepare-medium-lazy-guards.py)

A compact open-addressed table preserved the original hash chains
while reducing the history row from 151,712 to 86,176 bytes. Its
paired runtime increased by 20.9% at 4 KiB and 38.8% at 8 KiB.
The alternate Huffman tree, small-alphabet sort, and direct tally
scan also preserved the streams. The first two small-alphabet
sort forms hit the control-block limit and the exact branch schema
check, respectively. The third form compiled using one canonical
code path and a common dynamic workspace.
[Compact table](prepare-medium-compact-index.py) · [Huffman variants](prepare-medium-huffman-build.py)

## Diagnostics

Checksum builds stopped at the parse-and-tally and codebook
boundaries. The parse-and-tally builds took 74.3% and 78.5% of
the paired complete encoder time at 4 KiB and 8 KiB. The builds
that also prepared the codebooks took 89.9% and 87.5%. The
checksum and changed native layout are part of those measurements.
In the sampled baseline, the outlined seek phase accounted for
326 of 1,529 main-thread leaf samples at 4 KiB and 437 of
1,535 at 8 KiB.
[Boundary builds](prepare-stage-probe.py) · [Measurement helper](measure-encoder-boundaries.py) · [CPU sampling](profile-medium-instructions.py)

## Replay

The pinned compiler, settings, and linker inputs reproduced the
native object, linked worker, and all 81 verification records.
[Build identities](build-pins.json) · [Linker recipe](../medium-block-trials/README.md)

```sh
gzip -dc selected.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
```

[Canonical bytecode](selected.mecb.gz) · [Compiler settings](compiler.mcfg) · [Trial sources](trial-sources.json.gz)
