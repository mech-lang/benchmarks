# MechDeflate release replay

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

Individual zero-duration readings are retained. The smoke report distinguishes
such readings from worker protocol or stream failures. Complete both scheduled
collections when only the timing requirement is affected. Reject acceptance
if any duration is zero, even with positive block means. A diagnostic score
can still be computed from the original block means. The verifier never
substitutes a time, adds repetitions or discards an observation.


## Boundary coverage

The compiler audit checks the tracked source at the recorded tree and runs
the maintained rejection fixtures. The additional Cargo filter covers the
private-page and transform tests, prepared match groups, prefix masks, sliding
products, and production read and writer recipes. The receipt subtracts
the 31 read and writer tests shared with checked-entry. The C11 tests cover
the public worker paths and forced launch failure separately.
