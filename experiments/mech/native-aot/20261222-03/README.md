# Mech native AOT

These are provisional Apple M3 measurements from December 22, 2026. Each median covers five complete processes, including startup, standard I/O and shutdown. The machine was on battery power with low-power mode disabled. All 50 full-size outputs matched the expected bytes. The programs also passed 149 additional input checks.

The [compiler revision](https://github.com/mech-lang/mech/tree/2b491b163d04b857d6ef79b2f5592b50b6260e5f) uses Cranelift and the standalone process host. The managed launcher is outside this configuration. The [build record](build.json) contains compiler, source, object and executable hashes and commands. The [run record](runs.json) contains the measurements, input checks, power settings and environment for each program. These samples are excluded from rankings.

| Program | Median (s) |
| --- | ---: |
| [binarytrees](source/binarytrees.mec) | 0.310603 |
| [fannkuchredux](source/fannkuchredux.mec) | 1.552026 |
| [fasta](source/fasta.mec) | 0.506772 |
| [knucleotide](source/knucleotide.mec) | 0.492043 |
| [mandelbrot](source/mandelbrot.mec) | 0.226195 |
| [nbody](source/nbody.mec) | 1.023308 |
| [pidigits](source/pidigits.mec) | 0.280786 |
| [regexredux](source/regexredux.mec) | 0.134152 |
| [revcomp](source/revcomp.mec) | 0.337601 |
| [spectralnorm](source/spectralnorm.mec) | 0.079580 |

## Implementation changes

- Fannkuch enumerates three pairs of permutations per group. Two elements swap within each pair and three elements rotate between pairs. After six permutations the first three positions return to their original order, so the carry starts at the next digit. Each permutation still contributes to the checksum and maximum.
- FASTA uses the compiler's affine recurrence analysis. Each independent block starts from the state for its exact position. Each step executes and the writer preserves block order.
- K-nucleotide processes eight partitions of window starts. Its source is unchanged.
- N-body stores displacement per time step as its velocity variable, applies the square of the time step to accelerations and converts kinetic energy back to physical units. The compiler schedules regions of 14 instructions.
- Spectral Norm divides each vector element by the denominator directly. The compiler can advance quadratic integer expressions by finite differences through division by two when the numerator is provably even. The program uses four rows, four unrolled vector operations and a scheduling grain of four.
- Reverse Complement uses the comment-aware parser and writes wrapped blocks without copying them into a second large buffer. This run wrote 254,166,745 bytes to a fresh regular file on each trial. The volume had about 1.2 GiB available. File I/O is a substantial component of this result.

## Reproduction

Use a clean checkout of the linked compiler revision, its offline Cargo dependencies, the macOS command-line tools, Homebrew GMP, Rust and Python 3.11 or newer. Run the following from the benchmarks repository with MECH set to the compiler checkout and BUILD set to a new directory.

```sh
python3 tools/qualification/mech_aot_build.py "$MECH" "$BUILD" --snapshot 20261222-03
python3 tools/qualification/mech_aot_run.py "$BUILD" "$BUILD/runs.json" --samples 5
```

The runner generates both FASTA inputs before timing. The recorded run reused byte-identical inputs through the optional `--input-dir` argument, with `large/stdout.bin` and `regex/stdout.bin` below that directory. Both modes verify the same SHA-256 digests. The runner takes a shared lock, checks for compiler and benchmark processes, alternates program order between rounds and times each child separately. It hashes full stdout after process exit and removes temporary streams. The build record uses `$MECH`, `$BUILD` and `$BENCHMARKS` for the compiler, build and suite roots. The run record uses `$INPUT` for the verified FASTA inputs.

The [previous snapshot](../20261222-02/) can be built with `--snapshot 20261222-02` and its corresponding compiler checkout.
