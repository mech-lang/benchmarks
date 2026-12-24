# Mech AOT source idioms on Apple M3

The ten programs use direct indexing, matches, state machines and comprehensions. Eight revised executables had lower measured medians. The other two, Mandelbrot and N-body, were byte-identical to the controls. The differences are small. The rows measure the combined source and compiler change and include run-to-run variation.

## Final sources and whole-process timings

The table links to the exact source for each measurement. Each control is the [previous release](../20261224-01) executable, measured again in the same session as the rewrite. The first three rows come from the three-version follow-up. The remaining seven come from the two-version study.

| Program | Previous (s) | Rewrite (s) | Speedup | Identical executable |
| --- | ---: | ---: | ---: | :---: |
| [Binary Trees](refined/binarytrees.mec) | 0.094451 | 0.093066 | 1.0149× | No |
| [Fannkuch Redux](refined/fannkuchredux.mec) | 0.683137 | 0.675077 | 1.0119× | No |
| [FASTA](refined/fasta.mec) | 0.130054 | 0.129551 | 1.0039× | No |
| [K-nucleotide](source/knucleotide.mec) | 0.428632 | 0.425748 | 1.0068× | No |
| [Mandelbrot](source/mandelbrot.mec) | 0.182541 | 0.182873 | 0.9982× | Yes |
| [N-body](source/nbody.mec) | 0.987208 | 0.988166 | 0.9990× | Yes |
| [Pi Digits](source/pidigits.mec) | 0.229758 | 0.228589 | 1.0051× | No |
| [Regex Redux](source/regexredux.mec) | 0.127632 | 0.127352 | 1.0022× | No |
| [Reverse Complement](source/revcomp.mec) | 0.081403 | 0.079440 | 1.0247× | No |
| [Spectral Norm](source/spectralnorm.mec) | 0.047356 | 0.046942 | 1.0088× | No |

The speedup is the old median divided by the new median. A value above 1 means the rewrite took less time. Each median covers 12 separate launches. All observations count. Timing starts before process creation and ends at exit, including input, output, and shutdown. The harness compiles and checks output outside the timed interval. All timed launches ran serially on AC power with Low Power Mode off. The harness reversed workload order on even rounds. The first study passed all 149 bounded cases. The follow-up passed the 29 cases for the three changed workloads. All 348 full-process launches matched the expected output hashes.

## Follow-up on the three slower rewrites

The initial study ran two versions consecutively, alternating the first position in an ABBA pattern. Each version started first six times. Three changed executables had higher medians. The table retains that result alongside a separate follow-up that ran the control, first rewrite and final rewrite in all six orders twice. No screening times enter the medians.

| Workload | Initial control (s) | First rewrite (s) | Follow-up control (s) | First rewrite again (s) | Final rewrite (s) |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Binary Trees](source/binarytrees.mec) | 0.096594 | 0.097632 | 0.094451 | 0.096696 | 0.093066 |
| [Fannkuch Redux](source/fannkuchredux.mec) | 0.683107 | 0.695360 | 0.683137 | 0.688949 | 0.675077 |
| [FASTA](source/fasta.mec) | 0.129174 | 0.131191 | 0.130054 | 0.128711 | 0.129551 |

Binary Trees groups sibling reads and builds six levels at a time. The tree still contains every node. Its executable grew from 790,832 to 823,856 bytes. Fannkuch processes whole batches separately and tests the old digit for a carry before writing its successor. FASTA names the line width and changes the scan block from 65,536 to 98,304 bytes. The final versions took less time than the control in 10, 9 and 6 of 12 rounds respectively. The FASTA results give little evidence of a repeatable speed difference.

[Follow-up builds](refined/plan.json) · [All three versions in execution order](refined/observations.json) · [Controller](refine.py)

## Changes by workload

Across the ten programs, the previous sources used 35 calls to `sequence/get`, eight to `control/while` and 14 to `string/concat`. The rewritten sources use none. The audit also covers selection, local mutation, conditional evaluation, duplicate calculations, arithmetic order, memory lifetime and parallel work distribution. Total UTF-8 source size fell from 21,979 to 20,444 bytes, including comments and whitespace.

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

The standalone applications retain the existing command-line and stream interfaces, including the record and scan writers. This keeps their I/O contract and launch cost consistent. The [catalogue admission](admission.json) includes 12 observations for each final source. The fastest and shortest rankings consider all qualified programs, including the earlier compact variants.

## Compiler checks

- [Typed gather lowering](https://github.com/mech-lang/mech/commit/b8f26b91cc) accepts a sort permutation in brackets and uses the existing gather operation. Tests cover integer, float and text results, lexical capture, invalid selectors and out-of-range indices.
- [Ordered matrix rows](https://github.com/mech-lang/mech/commit/4323645e91) recognizes a complete reciprocal-polynomial coefficient. It preserves the separate division and multiplication and the guarded fallback. This supports the alternative matrix expression. The timed program uses direct division.
- [Control lowering](https://github.com/mech-lang/mech/commit/2c084ec712) recognizes a guarded back edge with a direct terminal projection. It derives cached byte reads from fixed in-bounds positions in the initial and updated vectors. Conditional unit counts can use a short straight-line reduction when the range is known exactly. Parallel scans still require a proved affine transition, independent work and finite callbacks. The tests cover reordered fields, skipped and failing branches, counters above 255, invalid reads, and threshold equality.

The compiler test pass covered 79 library tests and 57 integration tests. The corresponding targets can be run from the Mech checkout with the same engine features. On macOS, point `C_INCLUDE_PATH` and `LIBRARY_PATH` at the system GMP include and library directories.

```sh
cargo test --release -p mech-gpu --no-default-features \
  --features sequence-cli,system-gmp,mech-engine/native-artifact,mech-engine/integer_bits,mech-engine/pure_text,mech-engine/map_ops,mech-engine/sequence_buffers,mech-engine/convert,mech-engine/sequence_sort \
  --lib --test native_sequence_admission --test control_fsm --test control_selection \
  --test control_counter_loops --test control_scan_blocks --test control_signed \
  --test control_postfix_selection --test control_record_batches -- --test-threads=1
```

## Reproduction

[Compiler and build recipe](build.json) · [New process records](runs.json) · [Control process records](paired.json) · [Pairing controller](pair.py)

From the benchmark repository root, verify the archived measurements with `python3 experiments/mech/native-aot/20261224-02/verify.py`. Add `--export /path/to/new-directory` to copy the ten final sources into a single directory. The verifier checks the corpus, both sets of source and executable hashes, matching outputs, arguments, environment, power boundaries, trial order and non-overlapping process intervals.

To rebuild the first study, set `MECH` to a clean checkout of [2c084ec712](https://github.com/mech-lang/mech/tree/2c084ec7120d0061a303b68c6abf32f4e1e26269) and `BUILD` to a fresh output path. The release build uses the repository toolchain, offline Cargo dependencies and system GMP.

```sh
python3 tools/qualification/mech_aot_build.py "$MECH" "$BUILD" --snapshot 20261224-02
python3 tools/qualification/mech_aot_run.py "$BUILD" "$BUILD/runs.json" --samples 12
```

For a paired rerun, replace the second command with the following. `BASELINE` must contain the original ten control executables. `INPUTS` must contain the two pinned FASTA streams at `large/stdout.bin` and `regex/stdout.bin`. Use a fresh `ARCHIVE` path. The same checks reject a rebuilt control with different executable bytes.

```sh
python3 experiments/mech/native-aot/20261224-02/pair.py "$MECH" "$BASELINE" "$BUILD" "$INPUTS" "$ARCHIVE"
```

To repeat the three-version follow-up, keep the qualified first build in `FIRST` and the original release binaries in `BASELINE`. The controller pins both sets of executables and the release toolchain. Set `FOLLOWUP` to a new output directory.

```sh
python3 experiments/mech/native-aot/20261224-02/refine.py --run "$MECH" "$BASELINE" "$FIRST" "$FOLLOWUP"
```
