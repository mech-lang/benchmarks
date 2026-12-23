# Parallel prefix flips, bitmap bounds and pairwise updates

[Compiler revision](https://github.com/mech-lang/mech/tree/fdc832e8a70427ee69c90c3f875936181a0b9d1b) · [Build commands and hashes](build.json) · [Process measurements](runs.json)

Five serial rounds on an Apple M3 include startup, file I/O and shutdown. The runner alternated forward and reverse order and verified every full-size output, along with 149 additional input cases. These provisional measurements used battery power. They are excluded from the published rankings.

| Program | Median (s) | Median peak RSS (MiB) |
| --- | ---: | ---: |
| [binarytrees](../20261223-01/source/binarytrees.mec) | 0.159828 | 298.5 |
| [fannkuchredux](source/fannkuchredux.mec) | 1.336252 | 6.3 |
| [fasta](../20261222-05/source/fasta.mec) | 0.459905 | 8.3 |
| [knucleotide](../20261222-05/source/knucleotide.mec) | 0.438539 | 194.9 |
| [mandelbrot](source/mandelbrot.mec) | 0.222810 | 32.3 |
| [nbody](source/nbody.mec) | 1.055343 | 1.6 |
| [pidigits](../20261222-05/source/pidigits.mec) | 0.281353 | 7.3 |
| [regexredux](../20261222-05/source/regexredux.mec) | 0.132024 | 327.4 |
| [revcomp](../20261222-05/source/revcomp.mec) | 0.220222 | 200.7 |
| [spectralnorm](../20261222-05/source/spectralnorm.mec) | 0.057646 | 7.2 |

## Changes from the [previous run](../20261223-01/)

- **Fannkuch Redux** advances six independent permutations together. Each active permutation performs its own prefix reversals and counts its own flips. Finished lanes reverse one element, which leaves them unchanged. The Mech source retains a scalar path for a partial group.
- **Mandelbrot** tests a span against conservative interior bounds in Mech and advances two iterations at a time. The host maps coordinates to lanes, schedules rows and writes the bitmap. The compiler combines masks for compatible Boolean reductions only when the contributing comparisons and operands are available on the same path.
- **N-body** expresses the two planar coordinates and the third coordinate separately. The source evaluates all ten pairs, applies each signed impulse to its two bodies and sums the four contributions to each body in a stated order. The host supplies the turn count and prints the initial and final observations. This build uses the default SIMD emitter without scheduling or relaxed arithmetic switches.
- **Spectral Norm** retains the same source and column order. The scheduler rounds sufficiently large row groups up to a multiple of eight, with the last group clipped to the output. The run uses eight partitions and a grain setting of twelve. Integer range and divisibility checks still guard the coefficient recurrence.

## Reproduction

Use the [native build procedure](../20261222-03/#reproduction) with the revision above and `--snapshot 20261223-02`. The build clears inherited `MECH_*` settings, records all emitter options, and links the generated native objects into standalone applications. The same source and executable hashes apply to the bounded cases and full measurements. The raw records include the execution settings for each program.
