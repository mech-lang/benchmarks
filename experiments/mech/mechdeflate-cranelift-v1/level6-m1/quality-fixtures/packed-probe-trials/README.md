# Level 6 packed predecessor search on the M1

The selected Cranelift build won **63 of 81 fixtures in both timing
orders**. The paired baseline won the same 63 fixtures. All 81
streams reproduced the baseline bytes, independently inflated to
the input, and preserved the destination prefix. Seventy-four were
byte-identical to libdeflate and seven were smaller. The two builds
produced 2,555,263 Mech bytes versus 2,555,922 libdeflate bytes.

| Fixture | Prior Mech forward / reverse | Selected Mech forward / reverse | libdeflate forward / reverse | Selected time over libdeflate |
| --- | ---: | ---: | ---: | ---: |
| `prefix-natural-4096` | 51.12 / 51.01 µs | 43.34 / 43.14 µs | 26.85 / 27.13 µs | 1.601× |
| `prefix-natural-8192` | 125.30 / 125.26 µs | 110.00 / 110.16 µs | 59.57 / 58.99 µs | 1.855× |
| `reymont-prefix-1024` | 12.70 / 12.68 µs | 12.61 / 12.61 µs | 12.89 / 13.18 µs | 0.971× |
| `prefix-natural-1024` | 12.63 / 12.67 µs | 12.63 / 12.71 µs | 12.90 / 13.19 µs | 0.975× |
| `prefix-natural-1048576` | 22.42 / 22.46 ms | 22.37 / 22.42 ms | 12.80 / 12.83 ms | 1.745× |

The 4 KiB and 8 KiB text fixtures took **15.4%** and **12.4%** less
time than the paired Mech baseline. Across the 18 baseline losses,
the geometric mean of the paired runtime changes was 0.979×.
The full comparison used three cycles of all six actor orders
after warmup in each traversal. Each screen measured the 18 losses
and eight winning controls with the same schedule.
[Full and focused results](summary.json) ·
[Timing blocks, stream checks, and models](observations.json.gz)

The selected search keeps each rejected predecessor in a compact
read-only loop. In the eight-byte window, a prefix mask or cached
ending word establishes that a match can improve the current result
before the parser extends it. The parser retains the reference
attempt limits and lazy decisions. Seven exact-output variants
matched on all fixtures and 135 additional generated inputs.
The larger sliding-window variant also passed 57 generated boundary
checks. On the 1 MiB fixture its paired time rose from 1.747× to
2.043× libdeflate time.
[Medium search and byte-span changes](prepare-medium-split-search.py) ·
[Sliding-window checks](verify-sliding-search.py)

## Reverse planning trial

The reverse parser indexes recent three-, five-, and eight-byte
matches, evaluates each block backward, and stores one score and
selected edge per position. It produced **2,547,134 bytes** across
the 81 fixtures. All size checks passed, with 62 byte-identical
streams and 19 smaller streams. The prototype spent more time on
the large text inputs.

| Fixture | Reverse parser bytes | libdeflate bytes | Reverse parser time over libdeflate |
| --- | ---: | ---: | ---: |
| `prefix-natural-32768` | 9,517 | 9,609 | 4.775× |
| `prefix-natural-65536` | 18,465 | 18,751 | 4.673× |
| `heldout-slides-65537` | 18,164 | 18,452 | 4.671× |
| `prefix-natural-1048576` | 288,720 | 293,564 | 4.542× |

The two-position planner and the sparse-anchor policies traded
candidate visits for larger estimated streams. The archive retains
those model results and the tested search budgets.
[Reverse planning model](diagnostic/reverse-parse-cost.py) ·
[Anchor model](diagnostic/medium-anchor-model.py) ·
[Search budget model](diagnostic/medium-bounded-lazy.py)

## Replay

Both canonical bytecode replays reproduced their native objects,
workers, and all 81 checked streams byte for byte. The reverse build
and its replay also matched on 57 generated cases at block and
dispatch boundaries. Silesia remains the holdout.
[Build identities](build-pins.json) ·
[Prior build and linker recipe](../medium-block-trials/README.md)

```sh
gzip -dc medium-tight.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
```

[Saved compiler settings](compiler.mcfg) ·
[Selected source](medium-tight.mec.gz) ·
[Selected bytecode](medium-tight.mecb.gz) ·
[Reverse parser source](reverse-blocks.mec.gz) ·
[Reverse parser bytecode](reverse-blocks.mecb.gz) ·
[All trial sources](trial-sources.json.gz)
