# Initial bitmap evaluation and parallel matrix iteration

[Compiler revision](https://github.com/mech-lang/mech/tree/40e071fb9f169a140c13fdd38ae73e6336d4356f) · [Build commands and hashes](build.json) · [Process measurements](runs.json)

Five serial rounds on an Apple M3 include startup, file I/O and shutdown. The runner alternated forward and reverse order and verified every full-size output, along with 149 additional input cases. These provisional measurements used battery power. They are excluded from the published rankings.

| Program | Median (s) | Median peak RSS (MiB) |
| --- | ---: | ---: |
| [binarytrees](../20261223-01/source/binarytrees.mec) | 0.159110 | 298.7 |
| [fannkuchredux](../20261223-02/source/fannkuchredux.mec) | 1.328897 | 6.2 |
| [fasta](../20261222-05/source/fasta.mec) | 0.442687 | 8.3 |
| [knucleotide](../20261222-05/source/knucleotide.mec) | 0.444476 | 195.2 |
| [mandelbrot](../20261223-02/source/mandelbrot.mec) | 0.199936 | 32.3 |
| [nbody](../20261223-02/source/nbody.mec) | 1.056554 | 1.6 |
| [pidigits](../20261222-05/source/pidigits.mec) | 0.280427 | 7.3 |
| [regexredux](../20261222-05/source/regexredux.mec) | 0.135283 | 327.4 |
| [revcomp](../20261222-05/source/revcomp.mec) | 0.219879 | 200.7 |
| [spectralnorm](../20261222-05/source/spectralnorm.mec) | 0.055927 | 7.3 |

## Changes from the [previous run](../20261223-02/)

All ten Mech sources are unchanged. The build uses the standalone AOT frontends and the default floating-point rules. The compiler evaluates the first bitmap observation separately when it can derive every initial output bit from activated state. It still evaluates the stop predicate on actual inputs and only advances state if required. The matrix runtime keeps a pure iteration on its worker pool and assigns at least one full group of rows to each non-final chunk. The spectral norm run requests a grain of 128 per partition.

## What the compiler and hosts do

| Work | Defined in Mech | Compiler or host responsibility |
| --- | --- | --- |
| Binary Trees | Node construction and traversal, four expanded levels, arena capacity bound | Reserve multiple independent records together only for closed constructions with a single layout. Narrow handles only when all capacity bounds fit. |
| Spectral Norm | Coefficient formula, matrix applications, iteration count and normalization | Check polynomial degree, integer range, divisibility and exact representability. Accumulate independent rows in column order. Fall back to checked arithmetic when a proof fails. |
| Mandelbrot | Coordinate transform, interior tests, recurrence and escape test | The square image host supplies coordinates, schedules rows and writes PBM. The compiler derives masks and initial outputs from operations on the typed graph. |
| N-body | Initial values, ten pair interactions, accumulation order and energy | The fixed-shape host supplies the turn count and prints the initial and final observations. |
| Reverse Complement and K-nucleotide | Record markers, translation tables, keys, window widths and output | The reader verifies the line spacing from input bytes. Opt-in read-ahead may consume input beyond a failed write on separate regular files. |
| Fannkuch Redux and FASTA | Permutation batches and flips, random recurrence, thresholds and alphabets | Lower source operations to checked control flow and schedule independent work. |
| Regex Redux and Pi Digits | Patterns, replacement order and digit generation | Library routines provide byte regular expressions and GMP integer arithmetic. |

The generic scheduling settings affect work distribution. The benchmark harness selects the input sizes, checks outputs and times whole processes. These results cover the explicit standalone executables. The public managed frontend has a different admission policy.

## Reproduction

Use the [native build procedure](../20261222-03/#reproduction) with the compiler revision above and `--snapshot 20261223-03`. Build commands and environment settings are recorded in [build.json](build.json) and [runs.json](runs.json).

[Bitmap checks](bitmap-checks.json) compare 158 sizes with [a scalar Mech program](unconditional.mec) that always performs 50 iterations. The verifier runs the two executables sequentially and compares the complete byte streams. To repeat from this directory after building, run

```sh
python3 verify_bitmap.py "$MECH/target/release/mech-native-map" "$BUILD"
```
