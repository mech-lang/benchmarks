# Blood 0.0.19

These native Apple Silicon programs cover all ten Computer Language Benchmarks Game workloads. Each workload has a compact Blood implementation and a separate speed-oriented implementation. Five also include an unmodified program from the language authors. The implementation names describe design goals. The fastest and smallest endpoints are selected by measured median time and normalized application lines respectively.

## Measurements

The [explorer](https://mech-lang.org/benchmarks/#s=2~5=4&m=blood) ranks all 25 programs using 125 complete processes on AC power. The [speed-oriented series](native-v1/20261223-03/runs.json) has eight observations per program. The [full validation series](native-v1/ranked/full.json) supplies three observations per compact or original implementation. Its three additional checks per speed-oriented program confirm identical binaries and output and are kept separate from those eight observations. The earlier [battery checks](native-v1/preflight.json) supply no ranked samples.

## Programs

| Workload | Authors | Compact | Speed-oriented | Technique in the speed-oriented candidate |
| --- | --- | --- | --- | --- |
| N-body | [Original](source/author/nbody.blood) | [Source](source/compact/nbody.blood) | [Source](source/fast/nbody.blood) | Compute two pairwise interactions per SIMD operation |
| Mandelbrot | [Original](source/author/mandelbrot.blood) | [Source](source/compact/mandelbrot.blood) | [Source](source/fast/mandelbrot.blood) | Parallel rows, vectorized pixels and interior tests |
| K-nucleotide | — | [Source](source/compact/knucleotide.blood) | [Source](source/fast/knucleotide.blood) | Pack two-bit bases, distribute reading frames and merge standard-library maps |
| Spectral norm | [Original](source/author/spectralnorm.blood) | [Source](source/compact/spectralnorm.blood) | [Source](source/fast/spectralnorm.blood) | Process blocks of four rows with SIMD and a denominator recurrence |
| Reverse complement | — | [Source](source/compact/revcomp.blood) | [Source](source/fast/revcomp.blood) | Pre-size from standard input when available, compact records in place and reverse with SIMD table lookups |
| Fannkuch-redux | [Original](source/author/fannkuchredux.blood) | [Source](source/compact/fannkuchredux.blood) | [Source](source/fast/fannkuchredux.blood) | Distribute factorial blocks and flip pairs of permutations with byte shuffles |
| FASTA | — | [Source](source/compact/fasta.blood) | [Source](source/fast/fasta.blood) | Unroll four draws, binary-search unscaled cumulative probabilities and buffer output |
| Binary trees | [Original](source/author/binarytrees.blood) | [Source](source/compact/binarytrees.blood) | [Source](source/fast/binarytrees.blood) | Parallel batches with one standard arena allocation per node, including leaves |
| Regex-redux | — | [Source](source/compact/regexredux.blood) | [Source](source/fast/regexredux.blood) | Parallel separate matchers alongside an ordered chain of five substitutions with reusable buffers |
| Pi digits | — | [Source](source/compact/pidigits.blood) | [Source](source/fast/pidigits.blood) | GMP-backed integer operations in the sequential spigot, including both extractions |

## Provenance

The [Anomaly kernel suite](https://github.com/anomalyco/blood-benchmarks/tree/a093f1b164ce82a11b5e2d418816631dace3a19e/benches/clbg-kernels)
contains five single-threaded benchmark ports. Each original main.blood is retained byte-for-byte under its workload name with its corresponding package manifest. The driver supplies the full argument instead of using the [smaller upstream defaults](https://github.com/anomalyco/blood-benchmarks/blob/a093f1b164ce82a11b5e2d418816631dace3a19e/benches/clbg-kernels/BUILD.md). No upstream times enter the measurements. Anomaly also provides a [flat vector tree](https://github.com/anomalyco/blood-benchmarks/blob/a093f1b164ce82a11b5e2d418816631dace3a19e/benches/clbg-kernels/binary-trees-arena/main.blood) that reserves a single buffer per tree. It is outside this suite's per-node allocation comparison. See the [MIT license](upstream/LICENSE), [third-party notices](upstream/THIRD-PARTY-NOTICES.md) and [Benchmarks Game terms](upstream/BSD-3-Clause.txt).

The two local N-body variants adapt the [five-body simulation in Blood's compiler repository](https://github.com/anomalyco/blood/blob/1783fd50c4bf9ee34ca4092cb0171060d321eae5/bench/bvr/suite.blood#L979-L1064) under its [MIT license](BLOOD-LICENSE.txt). They accept the step count and print the two energies. The remaining local programs were written with OpenAI Codex from the workload requirements under the [suite license](../../../LICENSE). The exact serving model is unverified.

The regex programs use [Blood's own regex library](https://github.com/anomalyco/blood/tree/2d107f137191b2c89b36998034017627a48fbf34/pkg/regex). Compact pi digits uses Blood BigInt. The other uses GMP 6.3.0 for general integer operations. Only the generic service declarations are excluded from its application LOC. The computation, initialization, cleanup and output count. The [source-size audit](source-counts.json) includes physical lines and all normalization adjustments.

## Reproduction

Use the [macOS arm64 release](https://github.com/anomalyco/blood/releases/tag/v0.0.19), preserving its adjacent std-store directory. The [build record](native-v1/ranked/toolchain.json) pins the archive and executable hashes, source files, package manifests, library and link details. The runner needs an Apple M3, Apple command line tools, Homebrew GMP, and a local clone of anomalyco/blood containing tag v0.0.19. From the suite root, with the compiler on PATH and the upstream clone in a sibling directory named blood, use the following commands.

```sh
python3 tools/qualification/blood_counts.py --check
python3 tools/qualification/blood_run.py --compiler "$(command -v blood)" \
  --upstream ../blood --output .local/blood-0.0.19
```

The driver acquires the shared timing lock, compiles each program with release optimization level 3, checks [339 bounded outputs](native-v1/ranked/bounded.json), and verifies the [two generated FASTA inputs](native-v1/ranked/inputs.json) against known byte counts and hashes. Ranked runs require AC power and Low Power Mode off. Each fresh process includes startup, input, computation, output and shutdown. Compilation and validation occur outside this interval. Complete outputs must match the saved byte counts and SHA-256 digests, with the suite's finite 1e-8 absolute tolerance on the two N-body energies. The optional `--prepare-only` step stops before timing. Use `--resume` with the same directory to begin the measurement phase after preparation. A separate `--preflight` checks full outputs once and cannot supply ranked observations.
