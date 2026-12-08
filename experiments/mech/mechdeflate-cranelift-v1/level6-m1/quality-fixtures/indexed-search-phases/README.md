# Level 6 indexed match search on the M1

The full run recorded **65 of 81 wins in both timing orders**, up from
64 in the preceding full run. Both builds won the 8 KiB fixture in the
new run. The selected build took **10.49% less paired time** across the 17
losses from the preceding run. It reproduced all 81 Mech streams.
Seventy-four matched libdeflate byte for byte and seven were smaller.
Mech produced 2,555,263 compressed bytes versus 2,555,922 for libdeflate.

| Fixture | Prior Mech median forward / reverse | New Mech median forward / reverse | libdeflate median forward / reverse | Prior → new time over libdeflate |
| --- | ---: | ---: | ---: | ---: |
| `prefix-natural-4096` | 25.46 / 25.37 µs | 25.58 / 25.64 µs | 26.96 / 26.63 µs | 0.950× → 0.959× |
| `prefix-natural-8192` | 59.50 / 59.62 µs | 59.67 / 59.97 µs | 60.31 / 60.60 µs | 0.983× → 0.984× |
| `prefix-natural-16384` | 298.16 / 296.84 µs | 274.27 / 271.22 µs | 163.83 / 163.91 µs | 1.809× → 1.657× |
| `prefix-natural-32768` | 616.68 / 612.17 µs | 545.45 / 544.96 µs | 352.14 / 352.66 µs | 1.738× → 1.542× |
| `prefix-natural-1048576` | 19.40 / 19.42 ms | 16.93 / 16.88 ms | 12.97 / 12.81 ms | 1.504× → 1.309× |

The time ratios pool the paired results from both timing orders. The full
run and focused runs used three cycles of all six actor orders after a
warmup in each direction. Independent inflation checked every fixture's
input bytes and destination prefix. The selected build reproduced the
same streams on 135 generated inputs, 57 sliding-window boundary cases,
28 ending-word cases, and nine cases at the index cap. Silesia remains
the holdout.
[Per-fixture results](summary.json) · [Timing blocks and stream checks](observations.json.gz)

## Read-only search views

The indexed parser carries the input and predecessor views through the
search, lookahead, and block results. The same views reach the next call.
This lets the compiler generate two private checked search routines.
They accounted for 826 of 1,536 main-thread leaf samples at 1 MiB. The
generated entry accounted for 389 samples, down from 1,222 of 1,534 in
the preceding build. Both profiling workers preserved the native
instructions and reproduced the verified streams.
[Source transformation](prepare-indexed-views.py) · [Sampling recipe](profile-medium-instructions.py)

The shifted-match trials skipped a head already ruled out by the
previous byte mismatch while charging it to the original search
budget. The model counted 301 such heads in 819 lookaheads at 8 KiB.
The three native variants reproduced every stream. Their 8 KiB focused
results included a loss in at least one timing order.
[Source transformation](prepare-shifted-match-reuse.py) · [Lookahead model](diagnostic/shifted-match-reuse.py)

Testing the combined distance directly had a 0.21% paired improvement
across the 17 prior losses in its focused run. Bounding the visit by
the nearest ending candidate took 6.29% more time. Grouping the four
consecutive index stores took 1.19% less time and brought the 1 MiB
paired ratio to 1.290× in its focused run.
[Search and index transformations](prepare-indexed-phase-walk.py)

Advancing the extension past overlapping reads took 2.94% more paired
time across the previous losses. Joining the literal and match writes
took 0.82% less, and caching the distance slot with the token took 0.62%
less. These comparisons reproduced the same streams on all 81 inputs.
[Overlap source](prepare-indexed-overlap.py) · [Writer source](prepare-indexed-writer.py)

The 32-bit absolute index cut time by 5.7% on 32 KiB text and added 2.0%
at 1 MiB. A 16-bit absolute index bounded at 64 KiB cut time by 7.6% at
32 KiB. Its fallback beyond 64 KiB took 27.4% more time at 1 MiB in the
grouped-store trial. Combining both parsers in one artifact hit the
compiler's 8,192-control-block limit. The halfword index that decoded
positions relative to the query window reproduced the streams and
took 4.66% more time across the prior losses.
[Absolute index source](prepare-indexed-absolute-links.py) · [Relative index source](prepare-indexed-window-relative.py)

## Replay

The canonical bytecode reproduced the native object, linked worker,
and all 81 verification records.
[Build identities](build-pins.json) · [Build and linker recipe](../medium-block-trials/README.md)

```sh
gzip -dc selected.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
```

[Canonical bytecode](selected.mecb.gz) · [Compiler settings](compiler.mcfg) · [Trial sources](trial-sources.json.gz)
