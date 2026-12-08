# Level 6 match-loop and predecessor trials on Apple M1

The full comparison confirmed **65 of 81 wins in both timing orders**.
The match-loop build won 65 fixtures forward and 66 in reverse. The
intersection was the same 65 fixtures as the selected build. Across the
16 prior losses, the match-loop build took 1.12% less paired time than the
selected build. [All full and focused timings](summary.json)

Both builds passed all 81 size checks. Mech produced 2,555,263 raw
DEFLATE bytes versus 2,555,922 for libdeflate. Seventy-four streams
matched libdeflate byte for byte and seven were smaller. Independent
inflation and the destination-prefix check passed for every fixture.
[Timing blocks and stream checks](observations.json.gz)

| Fixture | Match-loop build, forward / reverse | libdeflate, forward / reverse | Paired time over libdeflate, forward / reverse |
| --- | ---: | ---: | ---: |
| 8 KiB natural text | 53.22 / 53.48 µs | 60.15 / 61.43 µs | 0.9304× / 0.8900× |
| 16 KiB Reymont | 162.19 / 160.16 µs | 156.56 / 161.36 µs | 1.0271× / 1.0063× |
| 16 KiB natural text | 162.38 / 160.48 µs | 157.57 / 161.66 µs | 1.0227× / 0.9999× |
| 32 KiB natural text | 372.57 / 372.96 µs | 356.17 / 355.01 µs | 1.0450× / 1.0538× |
| 1 MiB natural text | 14.503 / 13.976 ms | 13.303 / 12.894 ms | 1.1124× / 1.0807× |

Absolute times are medians. The paired ratios use times from the same
comparison blocks. Each traversal warmed up the workers and ran three
cycles of all six actor orders. Silesia is the holdout.

## Match loop and predecessor layouts

The match loop uses one branch to either record the match or finish the
literal run. The build took 3.39% and 3.50% less time than the paired
incumbent for Reymont at 16 KiB. It took 3.15% and 2.81% less for the
natural-text fixture at the same size. Both fixtures have the same input
hash and each invocation verifies its destination prefix.

The token replay counted 20,417 candidate visits at 16 KiB. Of these,
7,645 used the ending-word path. A two-byte suffix could reject 4,597 of
those candidates before an ending-word read. The indexed suffix tags
increased runtime when measured. An alternative stored a one-bit suffix
tag in the existing halfword link. It also increased runtime.

The grouped 32-bit ordinal index cut paired time by approximately 6% on
the 32,769-byte natural-text fixture and added 4% at 1 MiB. The biased
halfword traversal increased time at both sizes. The eight-byte probe
variants hit the compiler's 8,192-control-block limit. The archived
observations include these diagnostics and every measured loss.
[Trial sources](trial-sources.json.gz) · [Observed results](observations.json.gz)

## Replay

The match-loop build reproduced the native object, linked worker and all
81 fixture stream records from its canonical bytecode. It also passed
135 generated checks, 36 boundary checks with 24 block splits, 57
sliding-window checks, 28 ending-word checks and nine checks around
the 1 MiB index limit.
[Build identities](build-pins.json) · [Linker recipe](../medium-block-trials/README.md)

```sh
gzip -dc medium-scan-once.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
```

[Canonical bytecode](medium-scan-once.mecb.gz) · [Compiler settings](compiler.mcfg)
