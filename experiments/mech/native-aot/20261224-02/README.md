# Mech AOT source idioms on Apple M3

This experiment compares ten [rewritten programs](source) with the [previous release](../20261224-01). It measures the combined change to the source and compiler. The control uses the exact executable hashes from the previous release. Both sets of observations come from the same session.

## Whole-process timings

| Program | Previous (s) | Rewrite (s) | Speedup | Identical native object |
| --- | ---: | ---: | ---: | :---: |
| [Binary Trees](source/binarytrees.mec) | 0.096594 | 0.097632 | 0.9894× | No |
| [Fannkuch Redux](source/fannkuchredux.mec) | 0.683107 | 0.695360 | 0.9824× | No |
| [FASTA](source/fasta.mec) | 0.129174 | 0.131191 | 0.9846× | No |
| [K-nucleotide](source/knucleotide.mec) | 0.428632 | 0.425748 | 1.0068× | No |
| [Mandelbrot](source/mandelbrot.mec) | 0.182541 | 0.182873 | 0.9982× | Yes |
| [N-body](source/nbody.mec) | 0.987208 | 0.988166 | 0.9990× | Yes |
| [Pi Digits](source/pidigits.mec) | 0.229758 | 0.228589 | 1.0051× | No |
| [Regex Redux](source/regexredux.mec) | 0.127632 | 0.127352 | 1.0022× | No |
| [Reverse Complement](source/revcomp.mec) | 0.081403 | 0.079440 | 1.0247× | Yes |
| [Spectral Norm](source/spectralnorm.mec) | 0.047356 | 0.046942 | 1.0088× | Yes |

The speedup is the old median divided by the new median. A value above 1 means the rewrite took less time. Each median covers 12 separate launches. All observations count. Timing starts before process creation and ends at exit, including input, output, and shutdown. The harness compiles and checks output outside the timed interval. The two versions run consecutively, reversing their order in a repeating ABBA pattern. Each version runs first six times. The harness reverses workload order on even rounds. The host runs on AC power with Low Power Mode off.

The rewritten K-nucleotide program took 0.425748 s against 0.428632 s for its control. Fannkuch Redux took more time in 11 of 12 pairs and Binary Trees in nine. FASTA split the pairs evenly. The N-body and Mandelbrot executables had identical hashes across versions, so their timing differences measure run-to-run variation.

## Changes by workload

Across the ten programs, the previous sources used 35 calls to `sequence/get`, eight to `control/while` and 14 to `string/concat`. The rewritten sources use none. The audit also covers selection, local mutation, conditional evaluation, duplicate calculations, arithmetic order, memory lifetime and parallel work distribution. Total UTF-8 source size fell from 21,979 to 19,550 bytes, including comments and whitespace.

- **Binary Trees** uses small recursive building blocks for the bottom levels of the tree. The traversal still reads allocated nodes. Its leaf test checks the stored child reference. The arena lifetime and independent work ranges remain explicit.
- **Fannkuch Redux** uses state machines for permutation initialization, carry propagation, flipping and enumeration. One-based reads and local indexed assignments replace accessor functions. The six permutations remain explicit. The guard reads each leading byte directly, leaving the compiler to keep each projection in a register when possible.
- **FASTA** represents the probability distributions as columns. A filtered sum counts thresholds below or equal to the sample. The comparison excludes the final cumulative threshold. The generator advances the same random stream, including the continuation from the second record into the third. The build checks the required floating-point policy and inspects the object for floating-point division and comparison.
- **K-nucleotide** defines one histogram operation. Each query supplies its own width through its length. The count and label vectors share the same sort permutation through `counts[order]` and `keys[order]`. A missing query has count zero.
- **Mandelbrot** names the bounds of the period-two bulb, the block activity test and the intermediate iterate. Two iterations share the first squared values. Each block still computes eight pixels.
- **N-body** names the pair endpoints, kinetic energy and potential energy. The explicit gather order preserves the sequence of floating-point additions for each body's four interactions.
- **Pi Digits** uses a stream state machine, matches, a direct bigint comparison, and a range for line padding. It retains reusable bigint cells for the growing numerator and denominator. The pure arithmetic version pays for more temporary values.
- **Regex Redux** uses one formatting function and ordinary string addition. The independent counts precede formatting so waiting for one result cannot delay launching the rest.
- **Reverse Complement** separates reversal, alphabet translation and wrapping, then combines text with `+`. The record pipeline preserves the order of input records.
- **Spectral Norm** constructs the seed with a comprehension and applies `seed |19> step` before the last step. Division by the denominator stays explicit. Computing a rounded reciprocal and multiplying would change the floating-point operation order.

The standalone applications retain the existing command-line and stream interfaces, including the record and scan writers. This keeps their I/O contract and launch cost consistent. The study covers the fast AOT sources only. It does not change the published rankings or the separate compact variants.

## Compiler checks

- [Typed gather lowering](https://github.com/mech-lang/mech/commit/b8f26b91cc) accepts a sort permutation in brackets and uses the existing gather operation. Tests cover integer, float and text results, lexical capture, invalid selectors and out-of-range indices.
- [Ordered matrix rows](https://github.com/mech-lang/mech/commit/4323645e91) recognizes a complete reciprocal-polynomial coefficient. It preserves the separate division and multiplication and the guarded fallback. This supports the alternative matrix expression. The timed program uses direct division.
- [Control lowering](https://github.com/mech-lang/mech/commit/2c084ec712) recognizes a guarded back edge with a direct terminal projection. It derives cached byte reads from fixed in-bounds positions in the initial and updated vectors. Conditional unit counts can use a short straight-line reduction when the range is known exactly. Parallel scans still require a proved affine transition, independent work and finite callbacks. The tests cover reordered fields, skipped and failing branches, counters above 255, invalid reads, and threshold equality.

## Reproduction

[Compiler and build recipe](build.json) · [New process records](runs.json) · [Control process records](paired.json) · [Pairing controller](pair.py)

From the benchmark repository root, verify the archived measurements with `python3 experiments/mech/native-aot/20261224-02/verify.py`. The verifier checks the corpus, both sets of source and executable hashes, matching outputs, arguments, environment, power boundaries, trial order and non-overlapping process intervals.

To build a new copy, set `MECH` to a clean checkout of [2c084ec712](https://github.com/mech-lang/mech/tree/2c084ec7120d0061a303b68c6abf32f4e1e26269) and `BUILD` to a fresh output path. The release build uses the repository toolchain, offline Cargo dependencies and system GMP.

```sh
python3 tools/qualification/mech_aot_build.py "$MECH" "$BUILD" --snapshot 20261224-02
python3 tools/qualification/mech_aot_run.py "$BUILD" "$BUILD/runs.json" --samples 12
```

For a paired rerun, replace the second command with the following. `BASELINE` must contain the original ten control executables. `INPUTS` must contain the two pinned FASTA streams at `large/stdout.bin` and `regex/stdout.bin`. Use a fresh `ARCHIVE` path. The same checks reject a rebuilt control with different executable bytes.

```sh
python3 experiments/mech/native-aot/20261224-02/pair.py "$MECH" "$BASELINE" "$BUILD" "$INPUTS" "$ARCHIVE"
```
