# Level 6 predecessor layout and probe throughput on Apple M1

The selected Cranelift build won **81 of 81 fixtures in both timing
orders** against pinned libdeflate. It retained the 66 wins from the
preceding round and recovered all 20 wins lost when the
compression-size target was introduced. All 81 streams matched the
preceding Mech build. Seventy-four matched libdeflate byte for byte
and seven were smaller. Mech wrote 2,555,263 bytes versus 2,555,922.

| Build | Forward wins | Reverse wins | Wins in both orders |
| --- | ---: | ---: | ---: |
| [Preceding selected build](../sliding-scan-trials/README.md) | 66 | 67 | 66 |
| Predecessor cells first | 77 | 79 | 76 |
| Delayed match cap with live-link skipping | 77 | 79 | 77 |
| Packed counters with live probe admission | 80 | 81 | 80 |
| Packed prefix comparison | 80 | 79 | 78 |
| Four-byte probe and grouped literal census | 80 | 81 | 80 |
| Shared live probe admission | 79 | 80 | 78 |
| Checked word loads, selected | 81 | 81 | 81 |

The selected build wrote predecessor links at the front of the medium
parser's work buffer. Its indexed route checks for an expired link
before entering the search. The medium parser limits the maximum
match width only when extending a prefix and packs token counts and
matched-byte accounting into one word. The existing checked word
loaders preserve consolidated native reads in the predecessor loop.
Every case was independently inflated and its destination prefix
was verified.

`prefix-natural-16384` was the last fixture recovered. Its paired
ratios were 0.971201× forward and 0.933112× in reverse. Its absolute
medians were 153.374 µs and 150.699 µs for Mech, versus 156.918 µs
and 162.434 µs for libdeflate. The same input bytes and destination
capacity appear in `reymont-prefix-16384`, which recorded 0.964136×
and 0.930039×. Both fixture names remain in the fixed schedule.
The closest win was the 1 MiB fixture at 0.996090× forward and
0.986173× in reverse.

Each fixture has three cycles of all six actor orders after warmup
in each traversal. The per-fixture files include absolute times,
paired ratios, all timing blocks, and the checked compressed streams.
The 77-win build lost the 8 KiB natural fixture. The four-byte probe
also lost that fixture while recovering the 16 KiB fixture. All
full comparisons remain in the timing record.
[Per-fixture results](summary.json) · [All timing observations](observations.json.gz)

## Silesia holdout

The same worker recorded **0 of 12 timing wins in each order**.
The sum of average direction medians was 3.584 s for Mech
and 1.958 s for libdeflate, or **1.83×** libdeflate’s time.
Mech wrote 68,294,539 bytes versus 67,509,984,
**1.16% more** across the corpus. One stream matched byte for byte
and five were smaller. All 24 streams inflated to the original files.

| File | Mech ms | libdeflate ms | Forward time ratio | Reverse time ratio | Mech bytes | libdeflate bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| dickens | 257.893 | 146.366 | 1.7688× | 1.7588× | 3,857,502 | 3,859,436 |
| mozilla | 928.567 | 482.649 | 1.9255× | 1.9210× | 19,161,145 | 18,805,391 |
| mr | 199.324 | 103.856 | 1.9221× | 1.9232× | 3,594,622 | 3,648,644 |
| nci | 270.629 | 154.607 | 1.7666× | 1.7523× | 3,091,741 | 3,091,741 |
| ooffice | 146.508 | 74.960 | 1.9531× | 1.9773× | 3,155,115 | 3,072,378 |
| osdb | 143.849 | 82.642 | 1.2579× | 1.7266× | 3,650,116 | 3,660,266 |
| reymont | 145.077 | 87.089 | 1.6546× | 1.6687× | 1,876,269 | 1,876,257 |
| samba | 298.302 | 172.342 | 1.7287× | 1.8623× | 5,336,116 | 5,337,149 |
| sao | 178.162 | 109.155 | 1.6361× | 1.6332× | 5,473,823 | 5,335,405 |
| webster | 775.100 | 432.422 | 1.7952× | 1.7989× | 12,139,639 | 12,140,474 |
| x-ray | 189.246 | 81.504 | 2.3211× | 2.3193× | 6,274,022 | 5,998,438 |
| xml | 51.381 | 30.294 | 1.6988× | 1.6922× | 684,429 | 684,405 |

The Silesia results include both orders and every measured file.
[Per-file results](summary.json) · [Raw holdout timings](observations.json.gz)

## Replay

The 76-win, 80-win and 81-win builds reproduced the recorded native object,
linked worker, and all 81 stream records byte for byte. Rebuild the
selected artifact using its canonical bytecode and the matching
compiler profile.
[Build identities](build-pins.json) · [Linker recipe](../medium-block-trials/README.md)

```sh
gzip -dc medium-link-row-guarded-words.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
```

[81-win bytecode](medium-link-row-guarded-words.mecb.gz) ·
[80-win bytecode](medium-link-row-packed-admission.mecb.gz) ·
[76-win bytecode](medium-link-row.mecb.gz) ·
[Compiler settings](compiler.mcfg) · [Trial sources](trial-sources.json.gz)
