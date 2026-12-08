# Level 6 candidate filtering on the M1

The 11 trials recovered zero timing wins. The incumbent remains at
**63 of 81 in both timing orders**, with 18 losses. Every trial
reproduced the incumbent streams on all 81 fixtures.
Independent inflation checked the input bytes and destination prefixes.
The 81 streams included 74 byte-identical to libdeflate and seven
smaller, totaling 2,555,263 bytes versus libdeflate’s 2,555,922 bytes.
Each trial also matched the reference streams on 135 generated inputs. Five
variants passed an additional 57 sliding-window boundary checks each.

The timing comparison covered the 18 losses from the last complete
run and eight winning controls. Each comparison used the same compiler
profile for both Mech builds, three cycles of all six actor orders and
a warmup in each traversal. The archive also retains the preliminary
run, which used a different profile for the trial builds. The results
below use the matched runs. Silesia remains the holdout.

[Matched summary](summary.json) · [Matched observations](observations.json.gz) · [Preliminary observations](preliminary-observations.json.gz)

The table shows each incumbent and trial’s time divided by libdeflate’s
time. Each row comes from its own paired comparison.

| Trial | 4 KiB text | 8 KiB text | 1 MiB text |
| --- | ---: | ---: | ---: |
| Two fifth-byte groups | 1.606 → 1.939× | 1.832 → 2.091× | 1.746 → 1.739× |
| Three fifth-byte groups | 1.619 → 2.085× | 1.791 → 2.305× | 1.743 → 1.728× |
| Two cached bytes | 1.615 → 2.448× | 1.818 → 2.382× | 1.737 → 1.739× |
| Two-bit tag | 1.625 → 1.753× | 1.814 → 2.143× | 1.722 → 1.713× |
| Loop-entry checks on both paths | 1.628 → 1.621× | 1.832 → 1.801× | 1.738 → 1.783× |
| Batched refill | 1.600 → 1.612× | 1.831 → 1.847× | 1.742 → 1.785× |
| Distance floor on both paths | 1.618 → 1.651× | 1.819 → 1.878× | 1.732 → 1.766× |

## Candidate search

The grouped dictionary preserves the original depth limit by storing
the rank of each predecessor. When the match needs at least five bytes,
it jumps to the next predecessor in the fifth-byte group and counts the
skipped ranks against the same budget. The cached suffix variant checks
one or two bytes from the saved link before loading the candidate input.
The two-bit variant stores its fifth-byte tag in the unused high bits of
the existing halfword link.

The model reproduced the reference match choices on the eight fixtures
in the medium parser’s size range. With three fifth-byte groups it visited
3,238 predecessors instead of 3,840 on the 4 KiB text case, and 7,572
instead of 10,413 on the 8 KiB case. With two cached bytes, the model
counted 2,727 candidate prefix and ending reads instead of 3,936 at
4 KiB, and 5,086 instead of 10,552 at 8 KiB.
[Candidate counter model](diagnostic/grouped-search-cost.py)

The loop-entry variant tests the window cutoff and remaining depth at
the start of each iteration. The refill variants process four entries
at a time between sliding boundaries and preserve insertion order when
hashes collide. The lazy distance floor uses the nearest predecessor to
bound the match length that can replace the pending match. It retains
the original early stop at the preferred match length. The model raised
the floor on 182 and 500 probes at 4 KiB and 8 KiB, respectively, and
recorded 11 fewer match extensions on each.

## Replay

The canonical bytecode replays for the loop-entry and distance-floor
trials rebuilt their native objects and linked workers byte for byte.
Independent inflation then reproduced each of the 81 streams.
[Build identities](build-pins.json) · [Build and linker recipe](../medium-block-trials/README.md) · [Matched compiler settings](compiler.mcfg) · [Preliminary compiler settings](preliminary-compiler.mcfg)

[Loop-entry bytecode](all-entry-scan.mecb.gz) · [Distance-floor bytecode](window-distance-floor.mecb.gz) · [All trial sources](trial-sources.json.gz)
