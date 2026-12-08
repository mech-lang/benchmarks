# Level 6 fixed windows and read-only match phases on the M1

The selected build compiles the complete match search as one checked
read-only native phase. It won **61 of 81** fixtures in both traversals.
Each of its 81 outputs matched the previous Mech stream, preserved the
destination prefix, and independently decoded to the original input.
Seventy-seven streams were byte-identical to libdeflate and four were
smaller. The totals were 2,555,266 and 2,555,922 bytes, respectively.

| Fixture | Prior median forward / reverse | Selected median forward / reverse | libdeflate median forward / reverse | Selected time over libdeflate | Paired runtime change |
| --- | ---: | ---: | ---: | ---: | ---: |
| `reymont-prefix-1024` | 17.120 / 17.133 µs | 17.121 / 17.135 µs | 13.202 / 12.879 µs | 1.313× | −0.15% |
| `prefix-natural-1024` | 17.077 / 17.130 µs | 17.182 / 17.137 µs | 13.187 / 12.982 µs | 1.318× | +0.34% |
| `prefix-natural-4096` | 59.29 / 59.52 µs | 58.65 / 58.58 µs | 27.14 / 27.05 µs | 2.160× | −1.44% |
| `prefix-natural-8192` | 138.92 / 138.94 µs | 136.40 / 136.36 µs | 59.23 / 59.10 µs | 2.308× | −1.54% |
| `prefix-natural-32768` | 681.69 / 682.93 µs | 669.85 / 670.57 µs | 350.75 / 353.25 µs | 1.904× | −1.77% |
| `prefix-natural-1048576` | 22.59 / 22.58 ms | 22.21 / 22.24 ms | 12.89 / 12.82 ms | 1.728× | −1.63% |

The paired runtime fell by 1.26% across the 20 prior losses. The two
complete search phases each have a dense-view version and a checked
general entry. The inner-search-only phases and the combined predecessor
walk took longer across the prior losses. Silesia remains the holdout for
a build that qualifies on every regular fixture.
[Absolute times and strict counts](summary.json) ·
[Selected native phase details](numeric-phase-details.json)

Preparing the first fixed window byte by byte took the 4 KiB text fixture
to 7.388× libdeflate's time. Bulk copying through a dynamically shaped row
reduced that to 2.398×. Reading the original view directly took 2.258×
versus 2.197× for its paired incumbent. Each reproduced all 81 streams.
The rolling fixed-width prototype reached a checked layout refusal for
the array element type. The compiler also rejected the statically shaped
result of the existing bulk append operation. The archive retains those
diagnostics and the measured copies.

The compact two-key short parser lowered runtime on the two 1 KiB
fixtures. With a five-byte secondary key it took about 1.26× libdeflate's
time and produced 468 bytes on each input, versus libdeflate's 467.
Both outputs independently decoded. Re-encoding the header lengths in
the diagnostic kept that 468-byte result. The quicker short parser
therefore remains outside the selected build.
[Five-byte variant source](short-five-byte-key.mec.gz) ·
[Five-byte variant bytecode](short-five-byte-key.mecb.gz)

The full run and the 13 focused comparisons retain raw blocks from all
six actor orders in each of three cycles per traversal. The checked
stream hashes, unavailable build diagnostics, and short header and
parse estimates are in the same archive.
[All observations](observations.json.gz) ·
[Focused counts and ratios](screen-summary.json) ·
[Trial sources](trial-sources.json.gz)

## Replay

The selected build uses the compiler and profile from the previous
match-loop round. Replay reproduced the native object and worker hashes
and independently decoded every regular fixture.
[Compiler and linking recipe](../match-loop-trials/README.md) ·
[Build identities](build-pins.json)

```sh
gzip -dc readonly-complete-chain.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
```

[Selected source](readonly-complete-chain.mec.gz) ·
[Canonical bytecode](readonly-complete-chain.mecb.gz) ·
[Saved profile](compiler.mcfg)
