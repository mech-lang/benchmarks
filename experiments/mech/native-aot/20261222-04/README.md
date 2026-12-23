# Mech native AOT with specialized record prefixes

The [compiler](https://github.com/mech-lang/mech/tree/9ddcff5e44a4f2446bdb564a0f55e54110e5e349) selects single-byte or general prefix handling once per record. Both paths share the same treatment of line endings and partial lines. All ten Mech sources, generated object files and program build settings match the [previous snapshot](../20261222-03/). The linked runtime changed.

The [build record](build.json) and [observations](runs.json) cover five serial rounds on an Apple M3 on December 22, 2026. All 50 full-size outputs and 149 additional input checks passed. Each median includes startup, complete standard I/O and shutdown in the standalone host. The managed launcher is outside this configuration. Battery power, limited disk space and variation in file-write time make these observations provisional. They are excluded from rankings.

| Program | Median (s) |
| --- | ---: |
| [binarytrees](../20261222-03/source/binarytrees.mec) | 0.311978 |
| [fannkuchredux](../20261222-03/source/fannkuchredux.mec) | 1.549876 |
| [fasta](../20261222-03/source/fasta.mec) | 0.467454 |
| [knucleotide](../20261222-03/source/knucleotide.mec) | 0.486604 |
| [mandelbrot](../20261222-03/source/mandelbrot.mec) | 0.226918 |
| [nbody](../20261222-03/source/nbody.mec) | 1.034351 |
| [pidigits](../20261222-03/source/pidigits.mec) | 0.280548 |
| [regexredux](../20261222-03/source/regexredux.mec) | 0.133244 |
| [revcomp](../20261222-03/source/revcomp.mec) | 0.280185 |
| [spectralnorm](../20261222-03/source/spectralnorm.mec) | 0.079843 |

Use the [reproduction instructions](../20261222-03/#reproduction) with the compiler revision linked above and `--snapshot 20261222-04` on the build command. For the preceding build use `--snapshot 20261222-03` with its own compiler revision.
