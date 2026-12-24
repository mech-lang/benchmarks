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

## Repeat measurements

A [second run](repeat.json) used the same ten binaries, inputs, settings and output checks for seven serial rounds on battery power. It passed all 149 additional input cases and all 70 full-size runs. Both sets of measurements remain separate. Rerun the same measurement command with a new output path and `--samples 7`.

Free space on the output volume rose from approximately 1.3 to 2.0 GiB after removal of temporary build intermediates between runs. Reverse Complement wrote 254,166,745 bytes per process in both runs. Its median system CPU time changed from 0.145993 s to 0.056180 s. The difference between runs includes machine conditions and cannot be attributed to a change in generated code.

| Program | First median (s) | Repeat median (s) | Repeat range (s) |
| --- | ---: | ---: | ---: |
| binarytrees | 0.159110 | 0.157942 | 0.156753–0.160564 |
| fannkuchredux | 1.328897 | 1.341058 | 1.321908–1.380930 |
| fasta | 0.442687 | 0.323858 | 0.317036–0.329282 |
| knucleotide | 0.444476 | 0.446802 | 0.429845–0.455895 |
| mandelbrot | 0.199936 | 0.183836 | 0.181894–0.185280 |
| nbody | 1.056554 | 1.048781 | 1.046891–1.056741 |
| pidigits | 0.280427 | 0.280842 | 0.276578–0.282120 |
| regexredux | 0.135283 | 0.135770 | 0.132538–0.137288 |
| revcomp | 0.219879 | 0.114027 | 0.109000–0.118238 |
| spectralnorm | 0.055927 | 0.055615 | 0.055037–0.059039 |
