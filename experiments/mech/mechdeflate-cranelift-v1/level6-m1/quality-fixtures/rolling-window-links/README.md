# Level 6 sliding-window predecessor indexes on the M1

Both full retests kept the same **63 of 81 wins in both timing orders**.
The fixed-row build took **1.03% less time across the 18 losses** than
the preceding encoder. The explicit row-length check saved a further
**0.69%** in the second paired comparison. The 1 MiB natural text case
took 3.88% less time in the first run and 1.09% less in the second. It now
runs at **1.567× libdeflate time**. All 81 streams reproduced the prior
Mech build and preserved the destination prefix. Seventy-four were
byte-identical to libdeflate and seven were smaller. Mech produced
2,555,263 bytes versus 2,555,922 for libdeflate.

| Natural text fixture | Fixed row median forward / reverse | With length check median forward / reverse | libdeflate median forward / reverse | Selected time over libdeflate |
| --- | ---: | ---: | ---: | ---: |
| 4 KiB | 39.19 / 39.48 µs | 39.39 / 39.76 µs | 28.74 / 28.90 µs | 1.369× |
| 8 KiB | 96.26 / 94.74 µs | 97.56 / 95.31 µs | 66.19 / 66.59 µs | 1.459× |
| 32 KiB | 686.04 / 687.22 µs | 679.43 / 678.77 µs | 380.55 / 381.31 µs | 1.778× |
| 1 MiB | 22.08 / 21.99 ms | 21.83 / 21.76 ms | 13.84 / 13.95 ms | 1.567× |

Each run used three cycles of all six worker orders per traversal
after a separate warmup. Both complete retests covered all 81 fixtures.
The candidate screens covered the 18 losses and eight winning controls.
All 16 variants reproduced the 81 streams and independently decoded.
Declaring the row rank alone reproduced the same linked worker byte for
byte. The other 15 variants were timed.
[Timing results and margins](summary.json) · [Timing blocks, stream checks, and failed source forms](observations.json.gz)

## Fixed and rolling rows

The selected encoder builds a row of 16-bit distances before parsing
mixed input from 10,000 bytes through 1 MiB. Stored, periodic, and hybrid
dispatch still precedes this route. Offset the position stamps by one
window so a zero head automatically fails the distance bound. Clear the
head row, then seed position zero with a single write. Seeding inside
the comprehension substantially raised runtime in the first trials.
The selected source asserts the row length before parsing. That change
reduced the native entry function by 460 bytes. The 4 KiB and 8 KiB
cases took 0.32% and 1.26% more time in the paired retest.
[Fixed-row source generator](prepare-static-window-links.py) · [Row-length assertion](prepare-window-link-geometry.py)

The rolling encoder retains the previous window and fills ahead in
16 KiB or 32 KiB batches. A refill during a literal run resumes the
same search before the encoder checks the block's split conditions.
The borrowed-ring variant reserves 160 indexed positions so a lazy
match can finish without another refill check. Every deferral raises
the match score by at least three. There are at most 85 consecutive
lookahead probes, and an ending word starts at most 61 positions beyond
a probe. Both borrowed-ring variants reproduced the streams on 63
constructed refill and ring reuse cases. Their focused runtimes were
3.31% and 3.21% higher across the losses than the preceding fixed-row build.
[Rolling source generator](prepare-rolling-window-links.py) · [Bounded lazy scan](prepare-borrowed-window-lazy.py)

Median peak resident memory on the 1 MiB fixture was 5.14 MiB for the
original Mech build and 6.33 MiB for each fixed-row build. The seeded
32 KiB rolling build measured 4.84 MiB in the earlier memory comparison.
Each value comes from six fresh processes. The packaged observations include 135 generated checks
per trial, 57 sliding-window checks per window variant, and nine
tests around the 1 MiB admission limit for the fixed and rolling rows.
[Memory measurement](measure-static-window-rss.py) · [All source fragments](trial-sources.json.gz)

On the 1 MiB fixture, 1,236 of 1,535 main-thread leaf samples fell
in the preceding fixed-row encoder's entry function, compared with 553 of 1,535
for the original build. The fixed-row encoder's index-writing phase
accounted for another 180 leaf samples.
[CPU sample counts](cpu-sample-summary.json) · [Raw profiles](cpu-samples.json.gz)

## Replay

The saved Cranelift bytecode reproduced the native object, linked
worker, and all 81 verified stream records. Silesia remains reserved
for the build that wins all 81 regular fixtures.
[Build identities](build-pins.json) · [Linker recipe](../medium-block-trials/README.md)

```sh
gzip -dc selected.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
```

[Canonical bytecode](selected.mecb.gz) · [Compiler profile](compiler.mcfg)
