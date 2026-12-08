# Level 6 match-loop profiling on Apple M1

## Full comparisons

The dispatch-only candidate retained all **65 of 81 wins in both timing
orders**. It won 65 fixtures forward and 66 in reverse. Across the 16
prior losses, its paired time was 3.24% lower than the paired incumbent's.
The two 32,769-byte fixtures improved by 13.39% and 13.85%. The combined
writer and dispatch candidate recorded 64 wins in both orders after it
lost the 8 KiB fixture. [All timings and stream checks](summary.json)

| Fixture | Dispatch candidate time over libdeflate, forward / reverse | Candidate median, forward / reverse | libdeflate median, forward / reverse |
| --- | ---: | ---: | ---: |
| 8 KiB natural text | 0.9603× / 0.9477× | 54.07 / 57.59 µs | 54.66 / 62.53 µs |
| 16 KiB natural text | 1.0475× / 0.9949× | 163.71 / 171.72 µs | 155.97 / 172.65 µs |
| 16 KiB Reymont | 1.0381× / 1.0051× | 163.46 / 168.54 µs | 156.45 / 168.24 µs |
| 32,769-byte natural text | 1.0415× / 1.0440× | 376.87 / 403.27 µs | 361.28 / 387.72 µs |
| 32,769-byte Reymont | 1.0365× / 1.0334× | 374.80 / 390.06 µs | 360.60 / 377.34 µs |

The ratios use paired timing blocks. Each traversal warmed up every
worker and ran three cycles of all six actor orders. Both candidates
reproduced every Mech stream. Each passed all 81 size checks, with 74
streams byte-identical to libdeflate and seven smaller. Independent
inflation verified the input and the destination prefix on each fixture.
Silesia is the holdout. [Raw measurements](observations.json.gz)

## Native samples

The samples used the replayed match-loop build. A stripped copy preserved
the native instructions and reproduced each sampled stream. The generated
match scan accounted for 1,089 of 1,534 main-thread samples on 16 KiB
natural text and 1,193 of 1,533 on 32 KiB. At 32,769 bytes, the larger-input
scan and index builder accounted for 902 and 335 of 1,532 samples.
[Profiles, disassembly and stream hashes](observations.json.gz)

## Focused comparisons

The generated short-prefix loop rebuilt its comparison mask after each
rejected predecessor. Comparing the trailing-zero count directly cut
paired time by about 2% at 32 KiB. A fixed readable byte span preserved
the streams. Copying the input into that span increased time.

Using byte positions in the halfword index recovered the 16 KiB
natural-text case in the focused comparison and dropped the 8 KiB case
in the forward order. This index uses zero for absence and the high bit
to encode the seeded predecessor at byte zero.

The same index can accept inputs through 32,771 bytes. A matching
predecessor needs a four-byte key, so the final three bytes never need
index slots. Each 32,769-byte fixture previously used the larger-input
route. Its paired time fell by 17.5% for natural text and 15.4% for
Reymont in the corresponding focused comparison.
[All focused times and stream checks](summary.json)

The larger-input prefix comparison was also narrowed to a halfword.
The common hash bucket and the low halfword determine the full key
because the hash multiplier is odd. The build first removed an
out-of-bucket seed at position zero, which could only appear as the
oldest rejected candidate. It reproduced every benchmark stream. The
trial data includes both variants of the narrowed comparison.
[Trial sources and compiler diagnostics](trial-sources.json.gz)

## Replay

Both full candidates reproduced the native object, linked worker and
all 81 fixture streams from canonical bytecode. The dispatch-only build
passed 21 tests on both sides of the 32,771-byte limit and nine checks
around the 1 MiB index cap. [Build identities](build-pins.json) · [Linker recipe](../medium-block-trials/README.md)

```sh
gzip -dc match-loop-plain-tail.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
```

[Dispatch-only bytecode](match-loop-plain-tail.mecb.gz) · [Writer and dispatch bytecode](match-loop-writer-tail.mecb.gz) · [Compiler settings](compiler.mcfg)
