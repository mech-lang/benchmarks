# Two rejected scheduling changes after the M1 release run

Neither runtime patch is in the [frozen archive](../qualification/README.md). Both improved the already exposed mixed input by about 15% and both slowed other inputs. The release status remains rejected. These were separate development comparisons against a newly linked copy of the unchanged host at Mech 83ac87b6895ab442aeb1634529c5d3f3d9a7a328.

The [prior activity trace](prior-activity.csv) found a reservation of 3,855,824 bytes for work buffers, two launched history producers and zero eligible probes on heldout-mixed-131073. The [new first-access trace](runs/diagnosis/first-access.csv) verified 261 decoded streams. All 56 deferred starts began with page zero, which cannot be supplied by these producers. Parallelism can still help by starting early enough to prepare later pages.

## What happened

The [first proposal](runs/PLAN.md) kept the whole operation serial until at least one full stripe would fit past the initial window. The [second proposal](runs/demand/PLAN.md) kept the original schedule and delayed starting producers until an in-range probe. Both used the same frozen codec objects and libdeflate objects, with the requested change isolated to the runtime. No timing contains instrumented workers. Each study has two prespecified orders of all 249 non-whole-file Level 6 cases, with A–B–B–A visits, both lifetimes, both actor orders, 12 balanced rounds per visit and reverse traversal in the second half. The same-build control compares the identical worker in both roles.

| Study | Reused mixed input, control → proposal in µs | Ratio of summed medians, 12 same-length files | Ratio of summed medians, 56 deferred starts |
|---|---|---|---|
| Full stripe, order 1 | 763.5 → 645.8 | 1.170 | 1.054 |
| Full stripe, order 2 | 764.0 → 644.6 | 1.169 | 1.054 |
| In-range request, order 1 | 765.4 → 644.7 | 1.093 | 1.076 |
| In-range request, order 2 | 762.5 → 647.6 | 1.097 | 1.068 |

The last two columns show proposal / control for reuse. They measure the penalty to other work. The identical worker gave 0.997 on that mixed input reused and 1.006 fresh. The in-range proposal lost nine of the 20 wins against C among the 56 deferred starts in both orders of cases under each policy. Starting work when it is already needed can be too late. A useful next test is whether the logical extent of a scan permits any useful work, even when its backing input is much longer.

See [all group summaries](review/groups.csv), [every paired comparison](review/changes.csv), [the conservative exception list](review/exceptions.csv) and [analysis](analysis.log). The two proposals each contribute 498 correlated rows. The exception list includes any slower proposal, uncertain C comparison or losing order or visit half in either trial. The C_intervals columns compare the two descriptive intervals for time relative to C. They are diagnostics without a simultaneous coverage guarantee. Counts of changes in sign near parity can move even on the unchanged worker. C/C and A/A are reported without subtracting biases.

## Checks and replay

The public C consumers, budget boundary and failure preservation checks passed for both variants and control. Both implementations passed pre- and post-stream checks for each build. The in-range proposal also passed 28 focused Rust tests. Its [first test build](runs/demand/test1/build.log) failed to find an included Mech source in the isolated source copy. Supplying the unchanged checked source at its expected relative path fixed the build. The full-stripe proposal was discarded on its performance results. Its additional unit test was not run.

Use the independently obtained digest of SHA256SUMS, Python 3.14, and the same clean benchmarks revision, reference stage and brief as the release packet. Supply a new output directory.

~~~sh
python3 -B replay.py "$EXPECTED" "$Q/integrity-1217" "$BRIEF" "$LEVEL6" "$OUT"
~~~

The replay verifies the component receipts, plan and worker bindings, streams and raw timings, then recomputes the 2,490 lifetime rows and their comparisons. The release archive was not relinked or edited. Local build commands and diagnostic recipes use the original absolute development paths. The demand study retained the internal tag stripe for its second stream folder. Its input, worker, command and plan hashes identify the demand variant. The inactive standalone Cargo build cache was retired after hashing, keeping every linked worker and all measurements.
