# FASTA on Apple M3, 2026-12-24 UTC

The same [short Mech source](../../../experiments/mech/native-aot/20261223-07/short/source/fasta.mec) generated 250 million letters in **0.126144 s**, down from 0.300417 s. The [compiler and runtime changes](https://github.com/mech-lang/mech/compare/ac1e2721b2432f16e164040dfe17def5d7c00d68...58d6fe20dcfb5d4211c2ff2c44065f100c551a3c) produced a 2.382× speedup.

The compiler uses unsigned upper bounds to remove overflow guards when the largest possible sum or product fits. It counts packed comparison masks directly. The runtime formats proven independent scan blocks in their own disjoint output slices and writes completed batches in order while workers compute the next batch.

| Change | Before (s) | After (s) | Speedup |
|---|---:|---:|---:|
| Range proofs and SIMD counts on the old runtime | 0.300417 | 0.187623 | 1.601× |
| Ordered output with the same generated object | 0.187623 | 0.126144 | 1.487× |
| Combined changes on the short source | 0.300417 | 0.126144 | 2.382× |
| Expanded count source | 0.326750 | 0.124251 | 2.630× |
| Binary-search source | 1.512019 | 1.513684 | 0.999× |
| Binary-search source, independent repeat | 1.496785 | 1.483766 | 1.009× |

The first three rows describe **one** 12-round experiment. The first two isolate individual stages. The third gives the total speedup. Rows four and five are from a separate four-round check. The final row repeats the binary-search measurement over eight rounds. The short and expanded count sources produced identical objects and executables. Their elapsed times come from different sessions. Each row compares an identical program before and after the change. The binary-search program contains a loop in its mapping function, so the independent-block proof does not apply.

## What changed

The previous compiler proved upper bounds but used them to omit overflow checks only when narrowing the arithmetic to 32 bits. The redundant guards kept intermediate scalar comparison counts alive even when the final sum was vectorized. The new code checks the complete unsigned range independently of the chosen register width. It preserves every unproved guard, including intermediate results and values bounded only in a loop body that might never run.

The old runtime wrapped lines serially after joining each group of workers. Workers now reserve room for separators, generate into the end of each assigned slice and move completed rows forward in place. The calling thread owns publication. It checks block results in order and publishes only successful blocks before the first error. Two formatted buffers share a 16 MiB upper limit.

## Measurement

All builds keep `MECH_CONTROL_EXACT_FLOAT_COMPARE=0`. Each random draw retains the floating division and probability comparisons. The output contains 254,166,745 bytes and matches the [suite digest](../../../tools/qualification/lean_run.py). The three [frozen build records](builds.json) for the short program identify the original, the new code linked to the original runtime, and the identical generated object linked to the updated runtime. Compiler switches, object hashes and executable hashes are recorded for every variant.

The Apple M3 ran on AC power with Low Power Mode off. Each [wall-clock observation](runs.json) includes process launch, worker startup, output to a fresh regular file and shutdown. The driver validated output after exit. Runs were serial and order was balanced. All observations are retained for the Mech builds in this study. The primary run and a separate eight-round check of the short program interleaved another control. The latter recorded a median of 0.125354 s for the same Mech executable. Compiler and profiling jobs were excluded from timed runs.

In four [separate process profiles](counters.json) per build, median retired instructions fell from 21.77 to 6.39 billion. Median cycles fell from 5.51 to 2.48 billion. The median peak physical footprint increased from 3.7 MB to 11.2 MB. These are Apple process counters, collected at exit before reaping. The timing medians above exclude those profiles.

## Exploratory checks

The [development runs](exploration.json) keep their original cohorts. In the same six-round comparison the batched writer took 0.144189 s and overlapping computation with writing took 0.127277 s. In another six rounds, four blocks per worker took 0.130355 s and eight took 0.124795 s. The smaller window used less memory. The prototypes predate the correction for bounds in skipped loop bodies. Only the final build is used for the results above.

## Reproduction

- [Short source](../../../experiments/mech/native-aot/20261223-07/short/source/fasta.mec)
- [Expanded count source](../../../experiments/mech/native-aot/20261222-05/source/fasta.mec)
- [Binary-search source](../../../programs/mech/fasta/mech-fasta-final-compact-v2/fasta.mec)

Use the source paths and archived release recipes in [builds.json](builds.json) with the indicated compiler revisions. Build each revision in a clean checkout with the recorded compiler and application commands. Emit the three sources with the required environment variable and link with the recipe's native target flags. To isolate code generation, link the new short object with the prior checkout's application runtime and dependencies. Check that its object digest agrees with the combined build. Use the [native process driver](../../../tools/qualification/native_process.py) with argument `25000000`, empty stdin and a fresh file per trial. Check the length and SHA-256 of every file before discarding it.

Before timing, each new executable passed the 16 [bounded FASTA cases](../../shared/bounded-corpus-v1/cases/manifest.json) and [13 additional sizes](checks.json) spanning block and batch boundaries. Run `python3 verify.py` from this directory to check the archived identities, samples, outputs and reported ratios. This study leaves the published catalogue unchanged.
