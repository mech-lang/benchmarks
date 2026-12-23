# AC-power native process measurements

Blood 0.0.19 and all ten fastest sources match the recorded compiler and source hashes from the preceding snapshot. The compiler release archive, executable and upstream regex tree were verified before rebuilding. Each executable uses `build --release --opt 3`.

Eight serial rounds on an Apple M3 include process startup, input, computation, output and shutdown. Each process ran alone under the shared timing lock. The benchmark order reversed every other round, and executable order alternated between rounds. Every complete output matched its pinned bytes and hash. All 149 bounded input cases passed. Compilation and output verification are outside the timing boundary.

These are provisional observations, excluded from published rankings. They form a separate AC-power cohort and are not pooled with earlier battery measurements. Battery charge rose from 23% to 24% during the paired trials.

| Program | Median (s) | Range (s) | Median peak RSS (MiB) |
| --- | ---: | ---: | ---: |
| [binarytrees](../../source/fast/binarytrees.blood) | 0.206393 | 0.201659–0.210006 | 271.9 |
| [fannkuchredux](../../source/fast/fannkuchredux.blood) | 1.636152 | 1.601323–1.685088 | 2.9 |
| [fasta](../../source/fast/fasta.blood) | 0.652540 | 0.636683–0.686466 | 1.8 |
| [knucleotide](../../source/fast/knucleotide.blood) | 0.761290 | 0.758293–0.766137 | 337.1 |
| [mandelbrot](../../source/fast/mandelbrot.blood) | 0.229701 | 0.223203–0.234628 | 33.4 |
| [nbody](../../source/fast/nbody.blood) | 1.191361 | 1.187452–1.198631 | 1.8 |
| [pidigits](../../source/fast/pidigits.blood) | 0.391193 | 0.386386–0.394979 | 3.2 |
| [regexredux](../../source/fast/regexredux.blood) | 0.255090 | 0.248737–0.259548 | 268.0 |
| [revcomp](../../source/fast/revcomp.blood) | 0.121555 | 0.112660–0.127718 | 244.2 |
| [spectralnorm](../../source/fast/spectralnorm.blood) | 0.055099 | 0.052429–0.058449 | 3.0 |

Build commands, compiler versions, source hashes, binary hashes, runtime environment settings, input pins, output hashes and UTC timestamps are retained in the adjacent JSON records.
