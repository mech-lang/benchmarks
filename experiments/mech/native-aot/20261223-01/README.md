# Ordered matrix reductions and explicit tree traversal

[Compiler revision](https://github.com/mech-lang/mech/tree/4c1d0c335a567d44a972fa8ed65e31661420e4d3) · [Build commands and hashes](build.json) · [Process measurements](runs.json)

Five serial rounds on an Apple M3 include startup, file I/O and shutdown. The runner alternated forward and reverse order and verified every full-size output, along with 149 additional input cases. These provisional measurements used battery power. They are excluded from the published rankings.

| Program | Median (s) | Peak RSS (MiB) |
| --- | ---: | ---: |
| [binarytrees](source/binarytrees.mec) | 0.158367 | 300.3 |
| [fannkuchredux](../20261222-05/source/fannkuchredux.mec) | 1.568502 | 6.2 |
| [fasta](../20261222-05/source/fasta.mec) | 0.393661 | 8.3 |
| [knucleotide](../20261222-05/source/knucleotide.mec) | 0.440863 | 196.1 |
| [mandelbrot](source/mandelbrot.mec) | 0.256096 | 32.3 |
| [nbody](../20261222-05/source/nbody.mec) | 1.126147 | 1.6 |
| [pidigits](../20261222-05/source/pidigits.mec) | 0.281462 | 7.3 |
| [regexredux](../20261222-05/source/regexredux.mec) | 0.135263 | 327.5 |
| [revcomp](../20261222-05/source/revcomp.mec) | 0.181739 | 200.8 |
| [spectralnorm](../20261222-05/source/spectralnorm.mec) | 0.057949 | 7.2 |

## Changes from the [previous run](../20261222-06/)

- **Binary Trees** expands four levels of the traversal in Mech. The program allocates each node and reads each leaf, including the leaves of the long-lived tree. Each worker reuses an arena between trees.
- **Spectral Norm** uses the same source with a different matrix kernel. The compiler checks integer ranges, divisibility and representability before generating a floating-point recurrence. Each SIMD lane accumulates a different row in column order. A checked path handles short inputs, partial groups and failed range proofs.
- **Reverse Complement and K-nucleotide** use a record reader that verifies every delimiter before processing equal-length lines in batches. It handles irregular lines and mixed line endings with the ordinary scanner.
- **Mandelbrot** uses a square bitmap host. The Mech document declares the coordinate inputs in order and exports a scalar Boolean stop and a Boolean pixel vector. The host supplies dimensions and workers and writes PBM. Mech specifies the recurrence, interior tests and termination.
- **N-body** uses the fixed-shape host, which advances the source-defined state for the requested number of turns and prints the initial and final energies with nine decimal places. Neither floating-point build requests fused arithmetic, algebraic power substitutions or reassociation.

These runs use the standalone source-native executables. The [reproduction procedure](../20261222-03/#reproduction) requires the compiler revision above and `--snapshot 20261223-01`. The build discards inherited `MECH_*` switches before applying the recorded options. The runner checks the source and executable hashes, power source and other build processes. The recorded environment for each process includes its parallelism and scheduling settings.
