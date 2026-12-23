# AC-power native process measurements

Blood 0.0.19 and all ten fastest sources match the recorded compiler and source hashes from the preceding snapshot. The compiler release archive, executable and upstream regex tree were verified before rebuilding. Each executable uses `build --release --opt 3`.

Eight serial rounds on an Apple M3 include process startup, input, computation, output and shutdown. Each process ran alone under the shared timing lock. The benchmark order reversed every other round, and executable order alternated between rounds. Every complete output matched its pinned bytes and hash. All 149 bounded input cases passed. Compilation and output verification are outside the timing boundary.

These are provisional observations, excluded from published rankings. They form a separate AC-power cohort and are not pooled with earlier battery measurements. Battery charge rose from 88% to 89% during the paired trials.

| Program | Median (s) | Range (s) | Median peak RSS (MiB) |
| --- | ---: | ---: | ---: |
| [binarytrees](../../source/fast/binarytrees.blood) | 0.207704 | 0.203983–0.211428 | 271.9 |
| [fannkuchredux](../../source/fast/fannkuchredux.blood) | 1.607907 | 1.597491–1.628014 | 2.9 |
| [fasta](../../source/fast/fasta.blood) | 0.594092 | 0.588817–0.596477 | 1.8 |
| [knucleotide](../../source/fast/knucleotide.blood) | 0.752882 | 0.746297–0.756523 | 336.4 |
| [mandelbrot](../../source/fast/mandelbrot.blood) | 0.228827 | 0.227021–0.229534 | 33.4 |
| [nbody](../../source/fast/nbody.blood) | 1.193704 | 1.191778–1.198264 | 1.8 |
| [pidigits](../../source/fast/pidigits.blood) | 0.391923 | 0.391248–0.394802 | 3.2 |
| [regexredux](../../source/fast/regexredux.blood) | 0.252698 | 0.247754–0.256962 | 268.1 |
| [revcomp](../../source/fast/revcomp.blood) | 0.099608 | 0.097951–0.131640 | 244.2 |
| [spectralnorm](../../source/fast/spectralnorm.blood) | 0.058988 | 0.057218–0.064828 | 3.0 |

Build commands, compiler versions, source hashes, binary hashes, runtime environment settings, input pins, output hashes and UTC timestamps are retained in the adjacent JSON records.
