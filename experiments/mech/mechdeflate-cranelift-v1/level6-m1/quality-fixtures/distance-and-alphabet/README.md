# Level 6 alphabet census and sliding-window search on the M1

The selected build won **64 of 81 fixtures forward and 65 of 81 in
reverse**, with the same 64 winners in both. It took **2.11% less
paired time** across the 17 prior losses. The 8 KiB natural text
fixture took 1.76% more time than libdeflate forward and 1.57% less
in reverse. It remains the closest loss.

| Fixture | Prior Mech median forward / reverse | New Mech median forward / reverse | libdeflate median forward / reverse | Prior → new time over libdeflate |
| --- | ---: | ---: | ---: | ---: |
| `prefix-natural-4096` | 26.37 / 26.20 µs | 25.44 / 25.34 µs | 26.69 / 26.70 µs | 0.988× → 0.953× |
| `prefix-natural-8192` | 61.58 / 61.70 µs | 59.96 / 60.09 µs | 60.09 / 60.52 µs | 1.030× → 1.001× |
| `prefix-natural-16384` | 303.37 / 305.27 µs | 296.99 / 298.45 µs | 164.41 / 163.75 µs | 1.846× → 1.808× |
| `prefix-natural-32768` | 625.48 / 623.63 µs | 611.52 / 610.05 µs | 354.36 / 352.96 µs | 1.768× → 1.730× |
| `prefix-natural-1048576` | 19.97 / 19.86 ms | 19.42 / 19.42 ms | 12.97 / 12.94 ms | 1.535× → 1.498× |

The ratios pool paired blocks from both timing orders. All 81
streams reproduced the preceding build, independently inflated
to the original inputs, and preserved their destination prefixes.
Seventy-four matched libdeflate byte for byte and seven were
smaller. Mech produced 2,555,263 bytes versus 2,555,922 for
libdeflate. Thirteen focused comparisons covered the 17 prior
losses and nine controls, including the 4 KiB win.
Each run used three cycles of all six actor orders per traversal
after warmup. The selected build passed 135 generated cases,
57 sliding-window boundary cases, 28 overlap and ending-word
cases, and nine tests at the index admission cap. Silesia
remains the holdout.
[Per-fixture timings](summary.json) · [Timing blocks and verification](observations.json.gz)

## Alphabet census

The four-byte match floor is fixed once the original census would
find 45 distinct byte values. The selected source records distinct
ASCII bytes eight at a time in two bitsets and counts the populated
bits. Inputs where the short scan supplies no proof use the original
census. The medium and sliding-window routes use this proof at each
block's initial match-floor calculation.
[Alphabet source transformation](prepare-grouped-alphabet-floor.py)

The alphabet-only build beat libdeflate on the 8 KiB natural text
fixture by 1.27% forward and took 0.74% more time in reverse in its
focused run. Both timing directions used the same verified stream.

## Sliding-window search

A successful lookahead match exceeds the existing length floor.
The sliding-window parser uses that fact to simplify its comparisons
and bounded cursor arithmetic. The guard-only build spent 1.42% less
paired time across the 17 prior losses in its focused run.
[Guard source transformation](prepare-distance-guard-probes.py)

The indexed route accepts distances below 32,768. Using 32,768 for
an absent predecessor makes the distance sum fail the same window
check that rejects an out-of-window predecessor. The distance row
initializes the seed and fills all the other positions before search.
The normalized variant took 1.44% less paired time across the prior
losses than the combined alphabet and guard build. Its 1 MiB text
fixture took 1.502× libdeflate time in the same focused run.
[Distance source transformation](prepare-window-distance-sentinel.py)

The nearest-distance model reproduced the reference tokens on each
of the eight medium-range fixtures. Raising the floor from the
nearest predecessor removed up to 81 modeled lazy visits at 8 KiB.
The two native variants increased paired time on that fixture.
The indexed eight-byte probe and the medium matched-width variant
also increased paired time across the prior losses.
[Distance model](diagnostic/lazy-distance-bounds.py) · [Indexed word probes](prepare-indexed-word-probes.py) · [Medium match records](prepare-medium-matched-width.py)

## Medium index and search

The medium encoder computes its initial search floor once and
loads a query word only when a predecessor exists. Its forward
index updates hash heads in input order and writes the four
predecessor cells to consecutive positions. The medium changes
reproduce the same reference chains and match choices.
[Medium search admission](prepare-medium-seek-admission.py) · [Forward index stores](prepare-medium-forward-stores.py)

## Replay

The saved canonical bytecode reproduced the native object, linked
worker, and 81 verification records using the pinned compiler,
settings, and linker inputs.
[Build identities](build-pins.json) · [Linker recipe](../medium-block-trials/README.md)

```sh
gzip -dc selected.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
```

[Canonical bytecode](selected.mecb.gz) · [Compiler settings](compiler.mcfg) · [Trial sources](trial-sources.json.gz)
