# Development comparisons on the Apple M1

These programs write independent evidence. Only the release controller can
enter observations into the qualification score. Use absolute paths and a new
output directory per attempt. Keep partial runs on failure. Run one timing
process at a time on a quiet machine with no compilation in progress.

## Check the clock

From the release-closeout directory, set HISTORY to the directory prepared
by references.unpack and references.control, WORKERS to a batch_v2.build
output, PACKAGE to the package used for that build and PANEL to an unused
directory. Keep the original 81-case fixture stage and F campaign on disk.

```bash
for step in plan collect verify; do
    python3 -B -m panels.diagnose "$step" "$FIX12" "$F" "$CORPUS" \
        "$HISTORY" "$PACKAGE" "$WORKERS" "$PANEL"
done
```

This repeats three clock cases and five release fixture misses in their
original traversal and slot orders. The program reads the historic crossover
plan. Recorded groups include 48 intervals of 512 calls each on the three
short cases. Each case also has a startup, warmup, preflight, postflight
and ownership check. The full-file comparison is separate. Use the full
release command for all 93 inputs and all acceptance decisions.

## Isolate context construction

Set BASE and CANDIDATE to the two source roots, PUBLISHED to the extracted
reviewed package, PEERS to the directory with the original libdeflate.h and
encoder.o, libdeflate-alloc.o and libdeflate-arm.o, and HOST to a new folder.
ORACLE is the 186-row digest CSV specified in measure.py. STAGE is the Level 6
stage from replay.py. Both host variants share the same runtime dependencies.
Only the generated binding changes. The before binding never uses the new
method. Both use the original checked encoder objects. These are diagnostic
relinks. Neither is a substitute for a production build.

```bash
set -euo pipefail
python3 -B -m panels.relink "$BASE" "$CANDIDATE" "$PUBLISHED" "$PEERS" "$HOST"
for arm in before after; do
    python3 -B -m panels.race "$HOST/$arm" "$PUBLISHED" "$HOST/race-$arm"
done
mkdir "$RUN"
for slot in 1-before 2-after 3-after 4-before; do
    for level in 12 6; do
        python3 -B -m panels.measure "$HOST/${slot#*-}/matched" "$STAGE" "$ORACLE" \
            "$RUN/$slot-$level" fixtures "$level"
    done
done
python3 -B -m panels.report "$RUN" "$ORACLE" "$RUN.csv"
```

Other panel names are stress, sizes, extra and corpus. With the matched timer
the two sides use the same allocator family. Every arm pays output allocation,
prefix copy and release. Reused contexts are created outside measured steady
batches and fresh contexts are created and destroyed per call. Version 2
reports start through the first answer, including setup. An earlier first-call
timer could give zero ticks for the first compression in a reused context.
Both protocols reject nonpositive spans. Never subtract initialization time.
Preflight and postflight check both compressed streams, raw inflation, the
unconsumed tail, prefix and input. The process high-water mark covers all four
arms and validation. It cannot attribute memory use to one implementation.

Each trial reports a ratio of separate medians and both order splits. For
12 rotating rounds the third and tenth sorted paired ratios provide a
diagnostic sign interval for the median paired ratio. Nominal coverage is
96.14% under independent continuous draws. Scheduling and shared process
state can violate independence. Four rounds leave this interval unresolved.
These are exploratory summaries without multiplicity adjustment.

## Profile separately

Build profile.c in place of matched.c with the same includes, objects and
libraries. The default uses a 250 microsecond wall timer. Define PROFILE_CPU
for a 1 ms process timer. Both include address resolution outside the sampler.
Never time these executables as release workers.

```bash
python3 -B -m panels.sample "$SAMPLER" "$STAGE" "$ORACLE" "$PROFILE"
```

## Untimed worker and allocation controls

Use the same HOST, PUBLISHED, BASE, STAGE and PEERS as above. Select fresh
directories for TRACE, COUNTS, FAULTS and CONSUMERS. Build the trace in
isolation with the same generated objects as the historical release.
The trace collects work before output transfer. Requested and zeroed
payload bytes count logical requests. Some pages are mapped and can remain
untouched. The process peak RSS includes the harness and the input.

```bash
python3 -B -m panels.probes trace "$BASE" "$HOST" "$PUBLISHED" "$PEERS" "$TRACE"
python3 -B -m panels.footprint "$TRACE" "$STAGE" "$ORACLE" "$COUNTS"
python3 -B -m panels.thread_check "$TRACE" "$STAGE" "$COUNTS" "$FAULTS"
python3 -B -m panels.exercise "$CANDIDATE" "$PACKAGE" "$CORPUS" "$CONSUMERS"
```

The fault control interposes only on disposable processes. For each of
120 inputs, retain the regular invocation and an invocation that refuses
worker creation. Both must emit the same stream. A zero worker count on
the regular invocation means the case did not exercise thread creation.
The indexed worker counter includes the caller. A separate creation count
also observes background sliding history workers. The consumer check
verifies package files and runs all four C suites without release receipts.

## Verify all fixture clocks

Use the same six paths as the small diagnostic, with a new CLOCK directory.
Freeze the plan before the first measurement. No partial session resumes.
This exercises the actual release fixture collector and independent reader.
It does not include Silesia, the other level, or a release verdict.

```bash
for step in plan collect verify; do
    python3 -B -m panels.clock "$step" "$FIX12" "$F" "$CORPUS" \
        "$HISTORY" "$PACKAGE" "$WORKERS" "$CLOCK"
done
```

The complete run contains 3,888 actor groups, 186,624 positive elapsed
intervals and 5,895,936 measured calls. The lengths and actor slots follow
the original schedule. The groups table reports the shortest interval in
each group. The crossed table retains the scorer's signed percentage for
each of 486 fixture comparisons and its separate number of leg misses.

### Separate cross-input check

Use the same matched driver compiled with each object pair. Freeze the two executable hashes and the measurement code before drawing the workload. Capture the printed protocol and draw digests outside the run directory. Keep the executables at those paths for strict replay.

```sh
python3 -B -m panels.novel freeze "$BEFORE" "$AFTER" "$NEW"
python3 -B -m panels.novel draw "$BEFORE" "$AFTER" "$NEW"
python3 -B -m panels.novel run "$BEFORE" "$AFTER" "$NEW" "$PLAN_SHA" "$DRAW_SHA"
python3 -B -O -m panels.novel verify "$BEFORE" "$AFTER" "$NEW" "$PLAN_SHA" "$DRAW_SHA"
```

The development panel checks both levels on 54 generated inputs and uses equal lifetimes. It requires exact streams across compiler variants. Preserve both order splits and the entire draw, including any losses. Reserve separate unseen data for release evaluation.

## Check a runtime change with the same compiled modules

Use the panel paths above, an unused OUT and a separate directory for each mode. Run these builds one at a time. The shared Cargo target is only for dependencies. Both local crates must compile again in each directory. A cached copy of another treatment is invalid even if it reports the same answers.

```sh
for mode in baseline live serial no-sliding; do
  python3 -B -m panels.probes "$mode" "$MECH" "$HOST" "$PUBLISHED" "$PEERS" "$OUT/$mode"
done
python3 -B -O -m panels.test_probes
```

Baseline uses the same host template as the other three modes. The live treatment stops owner cleanup at the last occupied inline slot only when there is no overflow. Its patch applies to the temporary copy. The serial and no-sliding treatments exercise the existing refusal paths before the worker and backing claims. Only the diagnostic copies contain those switches. Use the matched measurement driver and retain every case. Disallow any unexpected standard error and retain each build log and receipt. The trace variant is for operation counts only.
