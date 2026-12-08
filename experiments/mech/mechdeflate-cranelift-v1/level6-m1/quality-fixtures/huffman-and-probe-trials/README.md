# Level 6 Huffman construction and match probes on the M1

The candidate won **61 of 81** fixtures in both counterbalanced
traversals, with the same 20 losses as the compact-history build.
All 81 compressed streams reproduced that build's output byte for byte.
They independently decoded to the original inputs and preserved the
destination prefix. Seventy-seven streams matched libdeflate exactly
and four were smaller. The totals were 2,555,266 bytes for Mech and
2,555,922 bytes for libdeflate.

| Fixture | Compact history forward / reverse | Candidate forward / reverse | libdeflate forward / reverse | Paired runtime saved | Candidate time over libdeflate |
| --- | ---: | ---: | ---: | ---: | ---: |
| `reymont-prefix-1024` | 20.96 / 21.02 µs | 17.32 / 17.27 µs | 13.20 / 13.13 µs | 17.61% | 1.324× |
| `prefix-natural-1024` | 21.05 / 21.03 µs | 17.31 / 17.27 µs | 13.18 / 12.85 µs | 17.67% | 1.333× |
| `prefix-natural-1048576` | 24.37 / 24.30 ms | 22.40 / 22.43 ms | 12.82 / 12.82 ms | 7.86% | 1.743× |
| `heldout-mixed-131073` | 0.829 / 0.833 ms | 0.802 / 0.798 ms | 0.977 / 0.972 ms | 3.67% | 0.821× |

Absolute times are per-call medians. Paired ratios use the geometric
mean of the three cycles of all six actor orders in each traversal.
The aggregate paired ratio across all 81 fixtures moved from 0.2985×
to 0.2889×. Silesia is held for a candidate that passes every fixture
on size and time.

Phase timing on the two 1 KiB fixtures put match finding at 7.6–7.9 µs,
literal and match tallying at 2.6–2.7 µs, and Huffman construction
and pricing at 7.3–7.7 µs in the instrumented compact-history build.
The focused trials use the uninstrumented workers. Frequency buckets
retain the original ascending frequency and symbol order. The selected
short-block variant packs the nonzero counts in ascending symbol order,
uses that list for sort and canonical code assignment, and prices fixed
and dynamic data during code assignment. Its saved profile enables the
existing checked vector pack. The focused pack-only trial improved both
1 KiB cases. A separate trial marking each symbol in a bitmap had higher
short-block times.

The compiler selects an exact scalar permutation as a Cranelift
`bitrev` instruction. The first full run's bytecode gained six
AArch64 `rbit` instructions with the compiler change. The guarded-probe
control built to the same object and worker bytes with either compiler.
The selected build reproduced 36 additional generated short streams
from the compact-history build and independently decoded them.
[Native regression](bit-reversal-tests.txt) ·
[Short stream checks](generated-stream-checks.json)

The long-input change separates the first-word comparison from later
ending-word comparisons and makes the four-byte read window explicit.
It retains the candidate order, search limits, and selected matches.
The alternative binary tree independently decoded all 81 fixtures and
produced 2,538,820 bytes. Fifty-nine streams were identical to libdeflate
and 22 were smaller. On the 1 MiB input it compressed to 283,356 bytes
versus 293,564 for libdeflate, and took 6.371× libdeflate's time versus
1.752× for the guarded-probe worker in the same focused run.

The archive includes every focused result, all verification hashes,
and every timing block from both full runs. The two instrumented phase
diagnostics include their warmups and per-actor measurements.
[Raw observations](observations.json.gz) ·
[Strict counts and per-fixture times](summary.json) ·
[Build identities](build-pins.json) ·
[All trial sources](trial-sources.json.gz)

## Replay

Use compiler revision `c36a3306f2ffbc26e36a9c8c2bdfa3412d3a9c32` with
the shared history compiler patch and the scalar reversal patch. Build
with the same Rust toolchain and Cranelift settings as the packed-read
run. The replay reproduced the selected worker and native object hashes
and independently decoded all 81 streams.
[Shared-history patch](../short-history-trials/compiler.patch) ·
[Reversal patch](bit-reversal.patch) ·
[Build and link settings](../packed-reads-and-indexing/README.md)

```sh
gzip -dc short-packed-symbol-prices.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
```

[Saved profile](compiler.mcfg) ·
[Selected encoder source](short-packed-symbol-prices.mec.gz) ·
[Canonical bytecode](short-packed-symbol-prices.mecb.gz) ·
[Earlier run bytecode](short-bit-reversal.mecb.gz) ·
[Binary tree source](tree-parser.mec.gz) ·
[Binary tree bytecode](tree-parser.mecb.gz)
