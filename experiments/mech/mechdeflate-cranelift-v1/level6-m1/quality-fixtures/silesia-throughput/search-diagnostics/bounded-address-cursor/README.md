# Level 6 address cursors and register caching on Apple M1

The cursor variants carry one input offset across the
predecessor walk. Both candidate addresses stay in the input
window while each predecessor gap moves the cursor backwards.
The compiler changes use otherwise unallocated caller-saved
FP registers to mirror private integer spills. The original
stack stores remain in place. The compiler refreshes each
mirror on a store or an uncached reload. Calls invalidate
mirrors and CFG joins require a valid mirror on every path.

The rebuilt compiler emitted an exact control object and
executable. The local witness exercised both branches around
an optional callback that overwrites caller-saved vector
registers. Register allocation checking passed. The profiled
cache prioritizes stack offsets from samples of the exact
qualified worker. The highest weighted offset was 0x3888.
The emitted root used three register copies in place of
three of the 18 static loads from that offset.

Each worker reproduced all 81 qualified fixture streams and
all 12 libdeflate Silesia streams. All streams independently
inflated and kept the destination prefix. The screens used
all six actor orders in both traversals on dickens, mozilla,
nci, webster, and x-ray. The prefix-cursor measurements include
varying M1 load. The profiled screen encountered a storage
failure before its first timed call. Timing started after
verifying the archived copies of compiler build files and
reclaiming their duplicate storage. The raw paired observations
are retained alongside the aggregated result.

| Candidate | Candidate | Paired Mech | libdeflate | Candidate / libdeflate | Change vs paired Mech |
| --- | ---: | ---: | ---: | ---: | ---: |
| prefix-cursor | 3.028458 s | 2.827735 s | 1.702274 s | 1.7791× | +7.10% |
| suffix-cursor | 1.974685 s | 1.932746 s | 1.278414 s | 1.5446× | +2.17% |
| mirrors | 1.899527 s | 1.885102 s | 1.249745 s | 1.5199× | +0.77% |
| profiled-mirrors | 1.939743 s | 1.948521 s | 1.287166 s | 1.5070× | -0.45% |

[Per-file timings and stream checks](observations.json.gz) ·
[Summary and build identities](summary.json) ·
[Compiler patch](call-path-spill-cache.patch) ·
[Sources and instruction samples](source-and-samples.tar.gz)

## Full profiled register-cache comparison

The candidate won 77/81 fixtures forward
and 81/81 in reverse. The paired incumbent
won 77/81 forward and
81/81 in reverse. Both missed the same
forward fixtures, `prefix-natural-32767`, `prefix-natural-32769`, `prefix-natural-33027`, `prefix-natural-65535`.
All 81 candidate streams preserved the incumbent streams,
including the seven smaller than libdeflate.

Across Silesia the candidate took 3.068071 s
and libdeflate took 2.001640 s (1.5328×).
The 12 compressed streams matched exactly and totaled
67,509,984 bytes for each worker. The qualified
2.819188 s worker has its separate 81/81 and Silesia runs.

[Full timings and stream checks](full-profiled-comparison.json.gz) ·
[Qualified worker and prior full runs](../neighbor-suffix-reuse/README.md)
