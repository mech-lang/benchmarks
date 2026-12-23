# Blood 0.0.19

These native Apple Silicon programs cover all ten Computer Language Benchmarks Game workloads. Each workload has a compact Blood implementation and a separate speed-oriented implementation. Five also include an unmodified program from the language authors. The implementation names describe design goals. The fastest and smallest endpoints are selected by measured median time and normalized application lines respectively.

## Measurements

The [language explorer](https://mech-lang.org/benchmarks/#s=2~5=4&m=blood) uses [165 complete processes](m3-v2/full.json) across 30 implementations. All executables were built from the published Blood 0.0.19 release with `BLOOD_CPU=apple-m3`. The [measurement plan](m3-v2/freeze.json) pins the compiler, sources, package manifests, executables and sample counts before timing. Eight samples cover each speed-oriented version and three cover each compact or original version. The earlier [battery checks](native-v1/preflight.json) and [default-target measurements](native-v1/ranked/full.json) are archived separately and excluded from these results.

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

### Additional speed-oriented implementations

The following suite programs retain their predecessors as independent candidates. Each source links to its own measurements through the explorer.

- [FASTA](m3-v2/source/fast/fasta.blood) assigns consecutive blocks of the random stream to workers and writes completed blocks in order.
- [Pi digits](m3-v2/source/fast/pidigits.blood) skips impossible output digits before performing both quotient checks.
- [Fannkuch-redux](m3-v2/source/fast/fannkuchredux.blood) processes six permutations at a time.
- [Binary trees](m3-v2/source/fast/binarytrees.blood) expands four levels while keeping the arena allocation for each node.
- [Spectral norm](m3-v2/source/fast/spectralnorm.blood) processes groups of 16 rows.

## Provenance

The [Anomaly kernel suite](https://github.com/anomalyco/blood-benchmarks/tree/a093f1b164ce82a11b5e2d418816631dace3a19e/benches/clbg-kernels)
contains five single-threaded benchmark ports. Each original main.blood is retained byte-for-byte under its workload name with its corresponding package manifest. The driver supplies the full argument instead of using the [smaller upstream defaults](https://github.com/anomalyco/blood-benchmarks/blob/a093f1b164ce82a11b5e2d418816631dace3a19e/benches/clbg-kernels/BUILD.md). No upstream times enter the measurements. Anomaly also provides a [flat vector tree](https://github.com/anomalyco/blood-benchmarks/blob/a093f1b164ce82a11b5e2d418816631dace3a19e/benches/clbg-kernels/binary-trees-arena/main.blood) that reserves a single buffer per tree. It is outside this suite's per-node allocation comparison. See the [MIT license](upstream/LICENSE), [third-party notices](upstream/THIRD-PARTY-NOTICES.md) and [Benchmarks Game terms](upstream/BSD-3-Clause.txt).

The two local N-body variants adapt the [five-body simulation in Blood's compiler repository](https://github.com/anomalyco/blood/blob/1783fd50c4bf9ee34ca4092cb0171060d321eae5/bench/bvr/suite.blood#L979-L1064) under its [MIT license](BLOOD-LICENSE.txt). They accept the step count and print the two energies. The remaining local programs were written with OpenAI Codex from the workload requirements under the [suite license](../../../LICENSE). The exact serving model is unverified.

The regex programs use [Blood's own regex library](https://github.com/anomalyco/blood/tree/2d107f137191b2c89b36998034017627a48fbf34/pkg/regex). Compact pi digits uses Blood BigInt. Both speed-oriented implementations use GMP 6.3.0 for general integer operations. Only the generic service declarations are excluded from application LOC. The computation, initialization, cleanup and output count. The [source-size audit](m3-v2/source-counts.json) includes physical lines and all normalization adjustments.

## Reproduction

Use the [macOS arm64 release](https://github.com/anomalyco/blood/releases/tag/v0.0.19), preserving its adjacent std-store directory. The [build record](m3-v2/toolchain.json) pins the archive and executable hashes, source files, package manifests, library and link details. The runner needs an Apple M3, Apple command line tools, Homebrew GMP, and a local clone of anomalyco/blood containing tag v0.0.19. From the suite root, with the compiler on PATH and the upstream clone in a sibling directory named blood, use the following commands.

```sh
python3 tools/qualification/blood_m3_counts.py --check
python3 tools/qualification/blood_m3.py --prepare --compiler "$(command -v blood)" \
  --upstream ../blood --build .local/blood-build --output .local/blood-results
python3 tools/qualification/blood_m3.py --run \
  --build .local/blood-build --output .local/blood-results
```

The driver takes the shared timing lock and builds each program in a separate directory at release optimization level 3. It checks the target CPU in the compiler's object records, verifies [385 bounded cases](m3-v2/bounded.json) and checks the hashes and sizes of [two generated FASTA inputs](m3-v2/inputs.json). The five originals retain the authors' source bytes. Each additional implementation has a separate program identifier and attribution.

The runner requires AC power with Low Power Mode off and reverses workload order on alternate rounds. Every interval includes process launch, worker setup, input, computation, output and shutdown. Compilation and validation occur outside the interval. Output checks use pinned byte counts and SHA-256 digests, with a finite absolute tolerance of 1e-8 for the two N-body energies.
