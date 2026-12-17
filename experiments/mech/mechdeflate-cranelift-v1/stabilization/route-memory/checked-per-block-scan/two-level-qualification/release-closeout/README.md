# MechDeflate release replay

This checkout uses `mechdeflate.level12.fixture-batch.v2`. The December 13
individual-call attempt remains rejected. Use the [unchanged individual-call
verifier](https://github.com/mech-lang/benchmarks/tree/754acdbb01b3f04ce0e1ccac1f2c76ff0f78d603) to read that protocol.

Use Apple M1, macOS, the pinned Rust nightly and Python 3.14. The command runs
one phase per call. Use clean compiler and evidence checkouts at the frozen
commits in the run receipt. Keep all three output directories outside the
checkouts. The build creates a new target-closeout in the compiler checkout.
Leave it in place for verification. The manifest, both modules and all timed
workers are checked from disk. A run requires the same absolute paths from
start to finish. For a different location, prepare the two stages there and
start a fresh run.

```bash
set -euo pipefail
# MECH_F_BUILD points to the original F build directory, including the
# pinned libmech_gpu_runtime.rlib and word-mismatch-order/bound/.
export MECH_F_BUILD
# Set M, B, CORPUS and WORK to absolute paths. WORK is an empty scratch directory.
X="$B/experiments/mech/mechdeflate-cranelift-v1"
ROUTE="$X/stabilization/route-memory"
Q="$ROUTE/checked-per-block-scan/two-level-qualification"
HERE="$Q/release-closeout"
F="$ROUTE/3a66a014c853e082ad907ed4db1673c9dadf0c69/F-m1-direct-20261127T162006Z"
python3 -B "$X/level6-m1/final-parallel/replay.py" "$CORPUS" "$WORK/level6"
python3 -B "$B/experiments/mech/mechdeflate-81-v1/replay_timings.py" --prepare-only --output "$WORK/fixtures"
inputs=(--mech "$M" --bench "$B" --package "$WORK/package" --relocated "$WORK/relocated"
        --level6 "$WORK/level6" --fixtures "$WORK/fixtures" --historical "$F"
        --corpus "$CORPUS" --run "$WORK/results")
for phase in build compiler-checks functional smoke performance; do
    bash "$HERE/qualify.sh" "$phase" "${inputs[@]}"
done
python3 -B "$HERE/verify-release-tests.py" "$WORK/results"
bash "$HERE/qualify.sh" verify "${inputs[@]}"
```

The preliminary Cargo test can be run once before the tooling freeze. In that
case supply its original unit receipt directory with --unit-receipt on build.
Include both the four grouped tests and the focused boundary test log from
run_unit. Otherwise build runs both Cargo commands first. A completed phase can be followed by the next
one only after validation. Preserve a failed run and use fresh outputs for
a corrected run. After an interruption before linking, or a harness
repair after a successful build, an explicit --cargo-cache-from /absolute/prior-run
on build allows Cargo to reuse dependencies. This requires the same compiler
commit, tree, host, recipe, inputs and schedule. Two immediate-child changes can reuse dependencies in a new run.
They are the exact 93a001f to d603376 test repair, which requires a new
link, and an audit inventory update that changes only the allowlist. The new run records and rechecks reused library hashes, invokes the full standard Cargo command
again and reruns every subsequent phase in fresh directories. No partial
session can resume. Verification can be repeated. It invalidates the prior
verdict before reading inputs. Exit 1 indicates invalid evidence, 2 indicates
a complete performance miss, and 0 requires a complete passing campaign.

## Scope and reference inputs

The Level 6 actor and Level 12 fixture and Silesia workers are linked by the
maintained public link script. The cc wrapper records actual argv, child
status, pre/post archive hashes and emitted executable hashes. The old direct
screen remains in its own historical packet. No direct timings contribute
to this verdict.

The F direct campaign tar contains two worker pairs. The route-memory-validation
pair matches the candidate entry in its pinned inputs.json and serves as the
historical F control. The candidate-build directory in that tar is the previous
control. Both the F recipe and rebuild receipt and the historical direct
campaign Python helpers under replay-support/historical are preserved verbatim.
The adapter resolves the archived binaries and metadata by digest, then calls
the maintained collector in public-drivers. Only its historical input resolver
is replaced. The recorded fixture controller, clock, scoring, allocations,
warmups, directions and slots are unchanged. The two actor stages and corpus
are verified against earlier receipts before use.

The stack and worker interposition C sources were recovered from the original
temporary runs. The interposer is freshly compiled as a strict C11 dynamic
library. The stack test sweeps checked admission and compares the transition
against each final native contract. The separate caller test rounds each
native bound plus 1 MiB of runtime and caller space to a 16 KiB boundary.
This is a tested thread size, not a minimum operating-system stack claim.

## Current production tests

The predicates use the current assembler to select transitive declarations,
then compile both source and decoded artifacts through the retained Cranelift
JIT harness. The literal-only bound is independently evaluated with integer
logarithms. Tests cover both sides of the inclusive price comparison, the
upper-bound shortcut, equal and changed costs and an empty payload with zero
through seven residual bits. The older literal-terminal positives and five
negative fixtures remain a separate regression using the original sealed
inputs from standard-frozen-regressions.

For p = min(n,6000), the triangular cache bound is 1 + p(p−1)/2. It exceeds the
257p alternative at 515, and 257p first exceeds 1500513 at 5839. Tests include
neighbors of each change, the 6000 clamp, the 4096 stability threshold, the
inclusive 10000 first-price threshold and the seven-byte stored tail. The
slide step changes at remaining length 32773, including after one and two
32768-byte windows. Node storage is min(n,304999) + 258, while length 305000
selects a 300000-byte maximum block. Both levels exercise all listed lengths
with flat, skewed and changing inputs, spare capacity, preserved caller bytes
and raw zlib inflation.

## Level 12 fixture batches

The handoff identified 312,164 zero individual durations across 72 groups.
F accounted for 164,433 and Roc for 147,731. The M1 clock has a 125/3 ns
tick. Adding individually timed calls cannot guarantee positive readings.
The new observation is the entire interval for one worker in one permutation.
Retain and score this experiment separately. No conversion of old records
into new samples is defined.

* Require the original historical F object, metadata and runtime. Their pins
  are in `replay-support/historical/rebuild_receipt.json`. A rebuild with a
  different runtime digest is insufficient. C and Roc objects and mimalloc
  are unpacked from the hash-checked minimal deployment in this checkout.
  Use a full benchmark checkout, including the archived compiler directory.
  The public code comes from the relocated two-level package. Worker rebuilds
  record commands, link maps, object digests and final executable digests.
* Start four workers per fixture. In the original alternating warmup order,
  run complete batches for at least 200 ms per actor and one preflight batch.
  Time 512 calls below 8 bytes, 64 through 1,024 bytes and one otherwise.
  All actors get the same number of measured calls. Use two full 24-order
  permutation cycles starting at the original case offset. Retain the final
  postflight batch, ownership acknowledgments and successful exits.
* Prepare loan descriptors, aliases, result slots and the reused public
  context before timing. F constructs and drops its heap in each call. Roc
  consumes its arguments while their borrowed aliases remain live. As in
  the original release, C creates and frees a compressor inside every call.
  The matched lifetime experiment is separate. All actors retain distinct
  outputs until after the end tick. Check each output, prefix, input,
  capacity and digest, require exact raw inflation and release each owner.
  Batching changes the live output set for small inputs.
* Keep the integer clock observations, counts, roles and output digests in
  `fixtures/<name>/raw.tsv.gz`, including each warmup batch. The verifier
  independently reconstructs the orders, counts and timebase. Reject zero
  or malformed ticks, missing calls, extra records, changed actors and bad
  outputs. Only for the scorer, divide hardware time by verified calls.
  Diagnostic medians describe those block averages. Retain the original
  crossover and full-file protocol, including the original Silesia workers.
  A complete fixture leg contains 491,328 calls. The three-session schedule
  contains 5,895,936 measured fixture calls.
* Functional validation includes the old and new workers on all 81 inputs.
  These driver checks and the separate pilot do not contribute scores.
  Before a collection, exercise the protocol on non-fixture inputs and run
  the parser mutation tests under Python optimization as well.

```bash
cd "$HERE"
python3 -B -m batch_v2.pilot "$WORK/results/batch-v2" "$WORK/relocated" "$WORK/pilot"
python3 -B -O -m batch_v2.test_protocol "$WORK/pilot/2/case" 0
```

## Boundary coverage

The compiler audit checks the tracked source at the recorded tree and runs
the maintained rejection fixtures. The additional Cargo filter covers the
private-page and transform tests, prepared match groups, prefix masks, sliding
products, and production read and writer recipes. The receipt subtracts
the 31 read and writer tests shared with checked-entry. The C11 tests cover
the public worker paths and forced launch failure separately.
