# Level 6 predecessor search on the M1

The selected build kept the same **63 of 81 timing wins in both orders**
and all **81 size passes**. It cut paired time by **2.11%** across the
18 losses. All 81 streams reproduced the prior Mech build, independently
inflated to the original input, and preserved their destination prefixes.
Seventy-four streams were byte-identical to libdeflate and seven were
smaller. Mech produced 2,555,263 bytes versus 2,555,922 for libdeflate.

| Fixture | Prior Mech median forward / reverse | New Mech median forward / reverse | libdeflate median forward / reverse | Prior → new time over libdeflate | Paired Mech time reduction |
| --- | ---: | ---: | ---: | ---: | ---: |
| `prefix-natural-1024` | 12.65 / 12.69 µs | 12.58 / 12.57 µs | 13.06 / 13.19 µs | 0.972× → 0.965× | 0.7% |
| `reymont-prefix-1024` | 12.70 / 12.63 µs | 12.54 / 12.57 µs | 13.06 / 12.80 µs | 0.975× → 0.967× | 0.8% |
| `prefix-natural-4096` | 36.60 / 36.93 µs | 32.68 / 32.61 µs | 27.08 / 26.58 µs | 1.372× → 1.217× | 11.3% |
| `prefix-natural-8192` | 91.08 / 91.10 µs | 82.65 / 82.87 µs | 62.56 / 62.65 µs | 1.445× → 1.311× | 9.2% |
| `prefix-natural-32768` | 629.04 / 628.60 µs | 623.90 / 623.16 µs | 355.53 / 356.30 µs | 1.770× → 1.754× | 0.9% |
| `prefix-natural-1048576` | 20.15 / 20.21 ms | 19.81 / 19.84 ms | 12.86 / 12.93 ms | 1.562× → 1.535× | 1.7% |

Times come from the same full comparison. The time ratios use paired
blocks and pool both traversals. Each traversal used three cycles of the
six actor orders after warmup. The archive includes two full comparisons
and all 16 focused comparisons on the 18 prior losses and eight winning
controls. Silesia remains reserved for a build that qualifies on all 81
fixtures.
[Per-fixture times and margins](summary.json) · [Raw observations and stream checks](observations.json.gz)

## Match search

The selected window search branches directly on predecessor validity.
The medium parser reaches the query load only if the predecessor can be
used. A model reproduced the reference token choices on all eight medium
fixtures. It counted 645 of 1,160 probes with empty predecessor lists at
4 KiB and 1,239 of 2,638 at 8 KiB.
[Window source transformation](prepare-window-search-branches.py) · [Medium source transformation](prepare-medium-search-branches.py) · [Probe model](diagnostic/count-empty-medium-probes.py)

The first full direct-branch comparison saved 1.76% across the losses
and recorded 63 forward wins and 62 reverse wins. The natural 1 KiB
fixture took 1.018× libdeflate time in reverse. The selected build also
checks short-input predecessor admission before probing and reuses the
loaded period mask. Both 1 KiB controls won in both orders in its full
comparison. The short-path variants independently verified 32 additional
inputs around their dispatch boundaries.
[Short-path source transformation](prepare-short-probe-gate.py) · [Period mask](prepare-packed-short-admission.py)

Absolute and biased position stamps took 6.13% and 5.56% more time
across the losses in their paired screens. The first two batched-miss
variants had a large regression at 4 KiB. Returning the current counted
row in every branch removed most of that regression, and the revised
variants took 0.26% and 0.58% more time across the losses than the
selected build. The two captured-span variants stopped with a checked
bounds error on `reymont-prefix-16384`. The observation archive records
both failing builds, inputs, and errors.
[Batching source transformation](prepare-medium-batched-misses.py) · [Captured-span source transformation](prepare-window-captured-search.py)

## CPU and memory

A symbol-stripped copy of the prior worker preserved its code bytes
and both sampled streams. The generated entry accounted for 1,126 of
1,526 main-thread leaf samples at 32 KiB and 1,250 of 1,527 at 1 MiB.
The hot predecessor walk repeated condition-materialization instructions
and reloaded the input extent and base. Median peak resident size was
6.33 MiB for both the prior and selected builds on the 1 MiB input.
Each memory measurement used six fresh processes.
[Instruction attribution](summarize-instruction-profile.py) · [Memory measurement](measure-static-window-rss.py)

## Replay

The saved canonical bytecode reproduced the native object and linked
worker byte for byte using the pinned compiler, settings, and linker
inputs. The rebuilt worker reproduced all 81 verification records.
[Build pins and replay identities](build-pins.json) · [Linker recipe](../medium-block-trials/README.md)

```sh
gzip -dc selected.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
```

[Canonical bytecode](selected.mecb.gz) · [Compiler settings](compiler.mcfg) · [All measured source fragments](trial-sources.json.gz)
