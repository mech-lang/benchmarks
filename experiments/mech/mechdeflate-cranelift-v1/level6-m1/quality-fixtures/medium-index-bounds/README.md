# Level 6 medium-block index and match search on the M1

The combined build retained the same **63 of 81 timing wins in both
orders**. It reduced paired runtime by **2.24%** across the 18 remaining
losses. All streams reproduced the previous Mech build, inflated to
the original input, and preserved their destination prefix. Seventy-four
streams matched libdeflate byte for byte and seven were smaller. Mech
produced 2,555,263 bytes versus 2,555,922 for libdeflate.

| Fixture | Prior Mech median forward / reverse | New Mech median forward / reverse | libdeflate median forward / reverse | Prior → new time over libdeflate | Paired Mech time reduction |
| --- | ---: | ---: | ---: | ---: | ---: |
| `prefix-natural-4096` | 34.31 / 32.85 µs | 29.34 / 28.51 µs | 28.02 / 26.86 µs | 1.229× → 1.060× | 13.7% |
| `prefix-natural-8192` | 86.26 / 88.01 µs | 70.81 / 72.19 µs | 65.15 / 64.61 µs | 1.350× → 1.116× | 17.4% |
| `prefix-natural-32768` | 655.12 / 659.83 µs | 654.08 / 658.16 µs | 370.66 / 374.08 µs | 1.771× → 1.762× | 0.49% |
| `prefix-natural-1048576` | 21.12 / 21.12 ms | 21.03 / 21.01 ms | 13.69 / 13.61 ms | 1.547× → 1.539× | 0.47% |

The ratios pool paired blocks from both traversals. The natural and
Reymont 1 KiB controls won each traversal, at pooled ratios of 0.969×
and 0.963×. The full run measured all 81 fixtures. Seventeen focused
runs covered the prior losses and eight controls. Each run used
three cycles of all six actor orders per traversal after warmup.
The final build also reproduced the streams on 135 generated inputs
and 28 constructed overlap and boundary cases. Silesia remains the
holdout.
[Per-fixture times and margins](summary.json) · [All timing blocks and verification records](observations.json.gz)

## Predecessor index

The backwards index reserves a cell for ordinal zero. A write from an
empty bucket lands in this cell directly. The four-key loop handles
full groups and a separate tail indexes the few remaining positions
at the beginning of the input. This preserves the order and depth
budget of every search.
[Index transformations](prepare-medium-index-layout.py)

The corrected layout puts 320 frequency cells first, then 10,000
predecessor cells, then the 65,536 bucket heads. Input length is below
10,000 on this route. The source asserts the row length and exposes
bounded indexes to the compiler. It proved all 12 write sites and six
scalar read sites in the index phase. The vector variant fell from
2,252 to 1,720 bytes before the hash change. The first layout used a
head offset that overlapped the last predecessor cells. It failed the
stream-identity check on a generated 9,998-byte input. The corrected
layout reproduced the reference stream.
[Layout and length assertions](prepare-medium-history-floors.py) · [Native proof and rejected streams](observations.json.gz)

The hash reads bits 16 through 31 of the product directly from a
loaded word. Bytes above bit 31 of the input cannot affect those bits.
The search returns the current match when the candidate record is
empty and runs match extension only for a live candidate.
[Hash extraction](prepare-medium-word-hash.py) · [Match refinement](prepare-medium-resolved-predecessors.py)

The padded-input trials reproduced the checked streams and increased
end-to-end time. Copying and padding only for index construction took
11.4% more time at 4 KiB and 9.7% more time at 8 KiB in its paired
screen.
[Padding trials](prepare-medium-padded-input.py)

## CPU profile

The prior worker's outlined index and seek routines accounted for
557 of 1,533 main-thread leaf samples at 4 KiB and 662 of 1,533 at
8 KiB. Its main generated entry accounted for another 769 and 771
samples, respectively. The profiling copy preserved the native code
and the verified compressed streams.
[Sampling recipe](profile-medium-instructions.py) · [Raw samples and symbol attribution](observations.json.gz)

## Replay

The archived canonical bytecode reproduced the native object and
linked worker byte for byte. The rebuild reproduced all 81 verified
streams using the pinned compiler, settings, and linker inputs.
[Build identities](build-pins.json) · [Linker recipe](../medium-block-trials/README.md)

```sh
gzip -dc selected.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
```

[Canonical bytecode](selected.mecb.gz) · [Compiler settings](compiler.mcfg) · [Trial sources](trial-sources.json.gz)
