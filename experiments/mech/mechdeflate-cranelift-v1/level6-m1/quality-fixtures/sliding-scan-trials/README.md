# Level 6 predecessor indexing on Apple M1

The selected build won **66 of 81 fixtures in both timing orders** against
pinned libdeflate. It won 66 forward and 67 in reverse. The 256 KiB
natural-text fixture was 0.37% faster forward and 0.82% faster in reverse.
The paired geometric mean across the previous 16 losses fell by 6.14%.
[Per-fixture timings and stream checks](summary.json)

| Natural-text fixture | Mech median, forward / reverse | libdeflate median, forward / reverse | Paired Mech time over libdeflate |
| --- | ---: | ---: | ---: |
| 128 KiB | 1.576 / 1.577 ms | 1.570 / 1.572 ms | 1.0032× / 1.0025× |
| 256 KiB | 3.177 / 3.177 ms | 3.189 / 3.205 ms | 0.9963× / 0.9918× |
| 1 MiB | 12.872 / 12.875 ms | 12.813 / 12.936 ms | 1.0051× / 0.9962× |

Each traversal warmed up all workers and ran three cycles of all six actor
orders. All streams independently inflated to the original input and
preserved the destination prefix. Mech produced 74 streams identical to
libdeflate and seven smaller ones, totaling 2,555,263 bytes against
2,555,922. [Raw measurements and verification](observations.json.gz)

## Index changes

The medium parser stores absolute 16-bit predecessor ordinals. Its shorter
end-of-input probe kept the existing wins while reducing the paired time
on the previous 16 losses by 4.65%. The index accepts inputs through
65,535 bytes and up to 65,538 bytes when three unequal adjacent byte pairs
bound the tally for any single literal. Independent stream checks covered
both sides of that admission rule and the 32,767-byte history cutoff.

The larger-input parser uses 16-bit hash heads. It rebases them once per
32 KiB of input and stores raw predecessor gaps. Each gap fits a halfword,
and the existing search rejects gaps of 32,768 or more. A bias calculated
once per window simplifies grouped insertion. The tests covered 36
boundary streams and independently compared every live gap with the
previous index representation. [Trial sources and diagnostics](trial-sources.json.gz)

## Follow-up comparisons

Packing the larger parser's scan counters into one word also retained all
66 wins. On that build, the 128 KiB case was 0.16% slower in the forward
order, and the 1 MiB case was 0.15% slower in reverse. The version that
skips expired links won the 128 KiB case in both orders and lost the
forward order on 1 KiB Reymont. The paired incumbent also lost that order
on 1 KiB Reymont in the same run. The hybrid index with packed counters
kept all 66 wins and brought four fixtures near 64 KiB to within 2.4% of
libdeflate in both orders. Fixed-capacity short tokens made the 1 KiB
Reymont case about 14% faster than libdeflate in each order. That version's
256 KiB fixture was slower forward. [All full comparisons](summary.json)

The largest generated match phase accounted for 1,080 of 1,534 main-thread
samples on 16 KiB natural text and 1,249 of 1,532 on 1 MiB natural text.
The register weights derived from a matching larger-input build increased
paired time by about 1.9% on 1 MiB. The compiler reproduced the streams for
all 81 fixtures. [Profiles and raw timing blocks](observations.json.gz)

## Replay

The selected build reproduced the native object, linked worker and all 81
fixture streams from canonical bytecode. The build identities pin the
Cranelift compiler, compiler settings, allocator and linker inputs.
[Build identities](build-pins.json) · [Linker recipe](../medium-block-trials/README.md)

```sh
gzip -dc scan-indexed-bias-epochs.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
```

[Selected bytecode](scan-indexed-bias-epochs.mecb.gz) · [Medium-parser bytecode](scan-sliding-cold-tail.mecb.gz) · [Compiler settings](compiler.mcfg)

The round also replayed the [packed-count](scan-indexed-packed-counts.mecb.gz),
[hybrid](scan-hybrid-packed-counts.mecb.gz),
[expired-link skip](scan-indexed-skip-expired.mecb.gz), and
[fixed-capacity short token](scan-short-bounded-tokens.mecb.gz) artifacts.
