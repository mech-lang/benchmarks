# Level 6 match-loop trials on the M1

The packed match result and preserved-register preference won **61 of 81**
fixtures in each traversal, with the same 20 losses as the paired
incumbent. All 81 streams independently decoded, preserved the destination
prefix, and matched the incumbent byte for byte. Seventy-seven were identical
to libdeflate and four were smaller. The totals were 2,555,266 bytes for
Mech and 2,555,922 for libdeflate.

| Fixture | Incumbent median forward / reverse | Candidate median forward / reverse | libdeflate median forward / reverse | Candidate time over libdeflate | Paired runtime change |
| --- | ---: | ---: | ---: | ---: | ---: |
| `reymont-prefix-1024` | 17.33 / 17.33 µs | 17.12 / 17.11 µs | 13.18 / 13.19 µs | 1.311× | −1.19% |
| `prefix-natural-1024` | 17.30 / 17.30 µs | 17.16 / 17.10 µs | 12.82 / 13.19 µs | 1.321× | −1.02% |
| `prefix-natural-4096` | 60.98 / 61.02 µs | 59.57 / 59.59 µs | 27.02 / 27.02 µs | 2.206× | −2.33% |
| `prefix-natural-8192` | 142.19 / 144.97 µs | 139.10 / 139.24 µs | 59.12 / 58.82 µs | 2.362× | −3.14% |
| `prefix-natural-1048576` | 22.41 / 22.43 ms | 22.54 / 22.60 ms | 12.80 / 12.93 ms | 1.755× | +0.73% |

The geometric mean of the paired candidate-to-incumbent times was 0.9987×
across all fixtures. Silesia is reserved for a worker that passes all 81
regular fixtures on runtime and size.

The two-second CPU samples captured the uninstrumented workers on the
1 MiB text input. The Mech predecessor loop loads its input base and some
loop values from stack slots. The reference loop keeps the relevant
bases in registers and branches directly on the word comparisons. Packing
the selected history node and remaining attempts into one scalar helped
some medium text inputs. Starting the history read earlier, comparing
shorter suffixes, widening the prefix comparison, and comparing both
words together increased the 1 MiB time in their focused trials.
[Mech sample](mech-1m.sample.txt.gz) ·
[libdeflate sample](libdeflate-1m.sample.txt.gz) ·
[Sampling command helper](profile-current-match-loop.py)

The alternative short parser uses bounded lookahead over the two latest
three-byte candidates and one six-byte candidate. It emits one byte less
on each of `320-overlap`, `reymont-prefix-1024`, and
`prefix-natural-1024`, with a total of 2,555,263 bytes and all 81 size
passes. Collecting matches only in the active lookahead and checking the
minimum length brought its two 1 KiB timings from about 1.72× to 1.37×
libdeflate in the focused comparisons. The paired incumbent took
about 1.33×. This parser remains an experimental alternative.
[Alternative source](match-short-bounded.mec.gz) ·
[Alternative bytecode](match-short-bounded.mecb.gz)

The full run and the focused trials used three cycles of all six actor
orders after a warmup in each traversal. The archive preserves every
order, elapsed time, output hash, and size decision.
[Complete observations](observations.json.gz) ·
[Strict counts and absolute times](summary.json) ·
[Focused comparisons](screen-summary.json) ·
[Trial sources](trial-sources.json.gz)

## Replay

Build with the compiler and the Cranelift settings described in the
preceding Huffman round. This round uses the same compiler binary. The
saved profile gives the root function's register allocator a preference
for preserved registers. Replaying the selected canonical bytecode
reproduced the native object and worker hashes and independently decoded
all 81 fixtures.
[Compiler and link recipe](../huffman-and-probe-trials/README.md) ·
[Build identities](build-pins.json)

```sh
gzip -dc match-combined.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
```

[Selected source](match-combined.mec.gz) ·
[Canonical bytecode](match-combined.mecb.gz) ·
[Saved profile](compiler.mcfg)
