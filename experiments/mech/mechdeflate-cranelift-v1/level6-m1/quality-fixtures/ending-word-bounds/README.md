# Level 6 ending-word bounds on the M1

The selected build took **3.72% less time across the 18 timing losses**
in a complete paired comparison. Both workers won the same **63 of 81
fixtures in both timing orders**. All 81 streams reproduced the incumbent
bytes, independently inflated to the inputs, and preserved the destination
prefix. Seventy-four were byte-identical to libdeflate and seven were
smaller. Mech produced 2,555,263 bytes and libdeflate produced 2,555,922.

| Natural text fixture | Prior Mech median forward / reverse | Selected Mech median forward / reverse | libdeflate median forward / reverse | Selected time over libdeflate |
| --- | ---: | ---: | ---: | ---: |
| 4 KiB | 42.63 / 42.68 µs | 39.52 / 39.54 µs | 27.02 / 26.82 µs | 1.468× |
| 8 KiB | 106.72 / 107.13 µs | 97.59 / 97.44 µs | 59.98 / 59.86 µs | 1.620× |
| 32 KiB | 659.58 / 659.61 µs | 637.11 / 636.66 µs | 353.43 / 352.32 µs | 1.806× |
| 1 MiB | 21.78 / 22.10 ms | 21.36 / 21.57 ms | 12.84 / 13.07 ms | 1.660× |

There were 18 balanced timing blocks per fixture in each traversal.
The focused comparisons included all 18 prior losses and eight winning
controls. The complete comparison included all 81 fixtures.
[Full and focused timing summaries](summary.json) · [Raw timing blocks and stream checks](observations.json.gz)

## Search change

An older predecessor can improve the current match only when its
ending word matches. If that ending word starts before the probe,
its hash must have been inserted already. The selected parser checks
the existing head table and stops searching older predecessors when
no such head is in range. Overlapping matches still use the ordinary
comparison. This adds no separate history table and preserves both
candidate order and the search budget.

The model reproduced the reference match choices on all eight inputs in
the medium parser's range. The broader interval filter cut modeled
predecessor reads from 3,840 to 939 on the 4 KiB natural fixture and
from 10,413 to 3,163 on the 8 KiB natural fixture. The selected
absence-only policy cut them to 1,467 and 4,752. The interval filter
spent more runtime testing its bounds in the native sliding-window
parser. Skipping just the leading interval preserved almost all of
the modeled read savings, with higher runtime in the combined test.
[Ending-word model](diagnostic/shifted-presence-cost.py) · [Source generator](prepare-ending-bounds.py)

The selected worker also reproduced the baseline streams on 135
generated medium inputs, 57 dispatch and sliding-window inputs, and 28
constructed collision, overlap, and rebase inputs. Two shorter-match
variants used the next ending word to avoid extension once the match
length was proven. Both independently verified all 81 fixture streams
and took more time across the 18 losses.
[Additional verification and trials](observations.json.gz) · [All source fragments](trial-sources.json.gz)

Reusing links from already copied input preserved all 81 size checks in
the three medium-parser trials. One variant saved a byte each on the
4 KiB and 8 KiB natural inputs. The two trials that changed the
sliding-window refill produced larger streams on 16 fixtures. All five
trials took more time across the 18 losses.
[Refill summary](copied-refill-summary.json) · [Timing blocks and stream checks](copied-refill-observations.json.gz) ·
[Build identities](copied-refill-build-pins.json) · [Sources](copied-refill-sources.json.gz)

## CPU samples

On the selected worker, the entry function accounted for 48% and 46% of
main-thread leaf samples on the 4 KiB and 8 KiB natural inputs. The
medium search phase accounted for 29% and 36%. On the 1 MiB input,
the two sliding-window search phases accounted for 59% of the samples
and the entry function for 34%. These are sample shares from separate
profiling runs.
[Leaf sample counts](cpu-sample-summary.json) · [Raw profiles](cpu-samples.json.gz) · [Symbol mapping](annotate-ending-samples.py)

## Replay

The saved canonical bytecode reproduced the measured Cranelift object,
the worker, and all 81 independently decoded streams. Silesia remains
the holdout for a build that qualifies on every regular fixture.
[Build identities](build-pins.json) · [Linker recipe](../medium-block-trials/README.md)

```sh
gzip -dc all-ending-absence.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
```

[Canonical bytecode](all-ending-absence.mecb.gz) · [Compiler profile](compiler.mcfg)
