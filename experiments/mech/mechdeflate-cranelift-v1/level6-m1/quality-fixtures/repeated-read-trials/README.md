# Level 6 match reads on the M1

The selected build has **63 of 81 timing wins against libdeflate in both
orders** and passes all 81 size checks. It produces 74 byte-identical
streams and seven smaller streams. These focused runs compare new
match-reader builds with that worker and the same pinned libdeflate.

| Candidate | Paired runtime change across the 18 losses | New timing wins |
| --- | ---: | ---: |
| Advance both cursors during match extension | +3.12% | 0 |
| Advance both cursors and overlap the final word | +2.94% | 0 |
| Use one ending word at match floor four | +4.07% | 0 |
| Also use one ending word for unambiguous prefixes at floor five | +4.41% | 0 |
| Move selected integer spills into unused vector registers | +0.81% | 0 |
| Admit the whole predecessor span before reading interior words | +2.05% | 0 |
| Count medium-block literal runs after matching | +1.37% | 0 |
| Count medium-block literal runs four bytes at a time | +1.89% | 0 |

Each build reproduced the incumbent streams on all 81 fixtures, 135
generated cases, and 57 generated cases around the sliding-window
boundaries. Every stream was independently inflated and the destination
prefix was checked. Each focused run timed all 18 losses and eight
winning controls. Each traversal used three cycles of all six actor
orders after a warmup.
[Per-fixture results](summary.json) · [Raw observations and verification](observations.json.gz)

The four-byte hash multiplier assigns distinct buckets to words that
differ only in their first byte. At match floor four, a regular
bucket and an equal word starting at byte one therefore establish a
five-byte match. The seeded bucket still compares both words. At floor
five the only possible low-halfword difference in a shared bucket is
37,015. The build takes the same shortcut when that difference cannot
fit in either direction. The source generator exhaustively checks the
integer residue conditions.
[Source generator](prepare-single-ending-word.py) · [All sources](trial-sources.json.gz)

A diagnostic emitter with the selected configuration reproduced the
measured worker's native object. Its instruction listing retains the
unsigned length comparisons in the main sliding-window phase. Enabling
the existing packed-span setting on the incumbent generated the same
native object and linked worker.


Moving spills cut the emitted stack-load count from 55 to 29 in the
medium seek phase and from 35 to 23 in the main sliding-window phase.
The count describes instructions in the compiled bodies. The paired
runtime result measures complete library calls. The second sliding
phase emitted the same stack-load count.
[Compiler setting](fp-spill-slots.mcfg) · [Instruction counts](summary.json)

The bounded-span build also passed 27 generated cases immediately
below, at, and above its admission thresholds. Extending the packed-span
proof to masked offsets alone reproduced the same native object.
[Bounded span source generator](prepare-bounded-predecessor-offsets.py) ·
[Compiled span phase](mech_compact_numeric_60284_vector.clif.gz)


The compiler proof for the inclusive comparison reduced the ordinary
compare count from 125 to 122 in each sliding search phase. In a paired
comparison at identical encoder source and settings, it took 0.21%
less time across the 18 losses. On the 1 MiB text input, the two
Mech workers took 1.793× and 1.777× libdeflate's time. Both timing
orders still had the same winning fixtures. All 81 fixture streams,
135 generated cases, 57 sliding-window cases, and 27 span-edge cases
matched the selected build. The benchmark archive contains the
experimental proof patch, build identities, and canonical bytecode.
[Compiler patch](inclusive-proof.patch) · [Canonical bytecode](bounded-offsets.mecb.gz) ·
[Timing blocks](observations.json.gz)
[Compiled phase](mech_compact_numeric_59816_vector.clif.gz) ·
[Build identities](build-pins.json) · [Compiler profile](compiler.mcfg)
