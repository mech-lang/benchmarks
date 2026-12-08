# Level 6 forward match selection on the M1

The forward parser independently decoded and preserved the destination
prefix on all 81 regular fixtures. It produced **2,547,786 bytes**
versus **2,555,922 bytes** for pinned libdeflate Level 6. Sixty-two
streams were byte-identical and 19 were smaller. Twelve text fixtures
improved in size over the paired Mech baseline, which produced
2,555,263 bytes.

The earlier full baseline recorded 61 speed wins in both traversals.
The nine focused trials each timed all 20 remaining losses and six
winning controls. They recovered zero timing wins on those 20 inputs.
Each traversal used three cycles of all six actor orders after a warmup.
[Earlier full run](../short-encoding-cost-trials/README.md)
· [All focused results](summary.json)
· [All timing blocks and checked streams](observations.json.gz)

| Fixture | Baseline Mech ms forward / reverse | Forward parser ms forward / reverse | libdeflate ms forward / reverse | Forward parser bytes | libdeflate bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| `prefix-natural-32768` | 0.672 / 0.670 | 1.090 / 1.091 | 0.351 / 0.353 | 9,580 | 9,609 |
| `heldout-slides-65537` | 1.361 / 1.348 | 2.237 / 2.234 | 0.742 / 0.751 | 18,251 | 18,452 |
| `prefix-natural-65536` | 1.373 / 1.364 | 2.320 / 2.282 | 0.766 / 0.754 | 18,579 | 18,751 |
| `prefix-natural-131072` | 2.851 / 2.767 | 4.879 / 4.712 | 1.626 / 1.572 | 36,701 | 37,163 |
| `prefix-natural-1048576` | 22.188 / 22.225 | 38.208 / 38.161 | 12.897 / 12.929 | 288,501 | 293,564 |

The planner considers recent four-, five-, and eight-byte prefixes.
It assigns an estimated bit saving to the match and its one- and
two-byte shortenings. It follows the best path through the block and
uses the existing Huffman writer. The model used exact prefix keys
and estimated a single dynamic block. The native trial used hashed
positions and 64 KiB blocks. The native build saved **5,063 bytes**
on the 1 MiB text case and took **2.958×** libdeflate's time.
[Forward cost model](diagnostic/forward-match-cost.py)

Two-second CPU samples placed 506 of 1,502 baseline samples in the
4 KiB match-search phases, 826 of 1,534 at 32 KiB, and 942 of 1,538
at 1 MiB. In the narrower-table forward build, its combined candidate
scan and path update accounted for 1,318 of 1,497 samples at 32 KiB
and 1,403 of 1,536 at 1 MiB. The native loop reloads the best score
from the stack. Carrying the score and backpointer in one value
lowered the 1 MiB paired ratio from 3.063× to 2.958× with identical
streams. The sample archive records the native instructions near
the sampled offsets.
[Sampling helper](profile-long-parser.py)

The overlapping read, early match-floor count, and combined
block-price trials reproduced every baseline stream. The overlapping
read increased the geometric mean paired runtime of the 20 losses
by 8.17%. Combining the early floor count and the price pass increased
it by 0.37%. Silesia remains the separate holdout.

## Replay

Both the sampled forward build and the packed-score build reproduced
their native object and worker byte for byte from canonical bytecode.
Both replayed workers independently decoded and reproduced every
regular-fixture stream. Use the pinned compiler and linker from the
[baseline build instructions](../short-encoding-cost-trials/README.md).
[Build identities](build-pins.json) · [Saved profile](compiler.mcfg)

```sh
gzip -dc long-forward-packed-best.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
```

[Packed-score source](long-forward-packed-best.mec.gz) ·
[Canonical bytecode](long-forward-packed-best.mecb.gz) ·
[Sampled forward build bytecode](long-forward-narrow-heads.mecb.gz) ·
[All trial sources](trial-sources.json.gz)
