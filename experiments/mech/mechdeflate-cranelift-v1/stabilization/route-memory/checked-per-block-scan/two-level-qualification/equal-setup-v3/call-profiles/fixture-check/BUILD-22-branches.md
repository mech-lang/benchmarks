# Which scalar choices should be evaluated eagerly?

The [previous experiment](results22-choices/README.md) simplified conditional expressions across 31 Level 6 functions but introduced two regressions at the pass boundary. Measure two further controls with the same [tested compiler and runtime](BUILD-22.md). Both omit the generated function selector and keep the original scope for comparison reuse. Both use the original Mech source, proof limits, host and peer objects. There are no changes at Level 12.

1. [Branch](check22-branch/config.patch) disables this optional phase conversion. Other compiler passes are unchanged.
2. [Leaves](check22-leaves/config.patch) lets each phase collapse a pure choice only if both values are already available and one select suffices. The pass may move zero instructions out of the arms. It uses the same general cost limits as the existing Level 12 policy.

Use the [fixture protocol](PLAN.md) on M1 in this order. Commit the checked builds, input pins, public API, capacity, denial, concurrent and lifetime receipts before any timing. Collect once per archive after builds exit. Compare fresh and reused setup on every fixture, keeping both alternating controls separate. Replay from both raw transcripts and require byte-identical ledgers. Run `python3 -B compare17.py results22-branches check22-choices check22-branch check22-leaves` for side-by-side comparison with the two full runs of candidate 17 and the previous phase selection experiment. Keep both peers' elapsed time, process CPU, thread counts and all regressions. Only the complete two-level protocol can replace the current Silesia and fixture results.

## Counting the conversions

The two combined-module logs include a separate Level 12 late rewrite. Filter with `awk '$2 == "scalar" && $NF > 0 { n++; total += $NF } END {print n, total}' choices.txt`. The [all-phase log](check22-choices/choices.txt) gives 68 Level 6 conversions in 31 functions. [With comparison reuse](check22-relations+choices/choices.txt) it gives 78 in 31. The additional seven in one Level 12 function are unchanged across the builds. No timing result depends on these diagnostic counts.
