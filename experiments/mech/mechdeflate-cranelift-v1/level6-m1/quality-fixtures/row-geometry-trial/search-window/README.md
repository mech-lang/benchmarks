# Predecessor window origins

The encoder computes the current window origins and the oldest usable
node before it scans the predecessor chain. The history table has a fixed
extent. The parser preserves the same candidate order and search budget.

All 81 M1 fixtures ran in both traversals with a warmup and three cycles
of the six balanced actor orders. The candidate and incumbent each won
61 timings in both traversals. Every compressed stream was identical to
the incumbent. Against libdeflate, 77 streams were identical and four
were smaller. Independent zlib verification covered the output prefix,
end of stream and decompressed bytes.

| 1 MiB natural fixture | Forward median | Reverse median |
| --- | ---: | ---: |
| Incumbent | 27.330 ms | 27.349 ms |
| Candidate | 24.947 ms | 25.049 ms |
| libdeflate Level 6 | 12.823 ms | 12.804 ms |

Across the two traversals the paired time ratio fell from 2.1295× to
1.9469× libdeflate, an 8.58% reduction. The 20 natural-text losses remain
above parity. Silesia qualification is pending the complete fixture gate.

Replaying the saved canonical bytecode with the pinned Cranelift
compiler and the recorded profile reproduced the native object and
worker exactly. The replay independently verified all 81 saved
compressed stream hashes. To regenerate the bytecode from source,
assemble the saved Level 6 source with the pinned shared writer, give
byte matrices an explicit one-row kind, and use the patched front end
with the recorded planner.

[Full and focused observations](observations.json.gz) · [Strict timing and size counts](summary.json) · [Build and replay identities](build-pins.json) · [Level 6 source](level6.mec.gz) · [Canonical bytecode](program.mecb.gz) · [Compiler profile](../../match-table-trials/compiler.mcfg) · [Compiler patch](../compiler.patch) · [Planner source](../plan.rs)
