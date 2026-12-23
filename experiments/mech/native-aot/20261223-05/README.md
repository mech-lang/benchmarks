# AC-power native process measurements

All ten sources are unchanged from the preceding snapshot. The compiler proves constant second differences before sharing them across independent matrix rows. Spectral Norm uses sixteen rows and column unrolling of four; its runtime grain setting is 128. The other programs retain their recorded settings. No relaxed floating-point build option is enabled.

Eight serial rounds on an Apple M3 include process startup, input, computation, output and shutdown. Each process ran alone under the shared timing lock. The benchmark order reversed every other round, and executable order alternated between rounds. Every complete output matched its pinned bytes and hash. All 149 bounded input cases passed. Compilation and output verification are outside the timing boundary.

These are provisional observations, excluded from published rankings. They form a separate AC-power cohort and are not pooled with earlier battery measurements. Battery charge rose from 23% to 24% during the paired trials.

| Program | Median (s) | Range (s) | Median peak RSS (MiB) |
| --- | ---: | ---: | ---: |
| [binarytrees](../20261223-01/source/binarytrees.mec) | 0.162788 | 0.154969–0.235969 | 298.1 |
| [fannkuchredux](../20261223-02/source/fannkuchredux.mec) | 1.366502 | 1.332995–1.427198 | 6.2 |
| [fasta](../20261222-05/source/fasta.mec) | 0.322629 | 0.317297–0.431657 | 8.3 |
| [knucleotide](../20261222-05/source/knucleotide.mec) | 0.456704 | 0.432984–0.524618 | 194.9 |
| [mandelbrot](../20261223-02/source/mandelbrot.mec) | 0.182659 | 0.179627–0.186757 | 32.3 |
| [nbody](../20261223-02/source/nbody.mec) | 1.045445 | 1.041869–1.051566 | 1.6 |
| [pidigits](../20261222-05/source/pidigits.mec) | 0.281717 | 0.275504–0.282609 | 7.3 |
| [regexredux](../20261222-05/source/regexredux.mec) | 0.137449 | 0.132965–0.158083 | 279.2 |
| [revcomp](../20261222-05/source/revcomp.mec) | 0.113042 | 0.108293–0.119069 | 200.8 |
| [spectralnorm](../20261222-05/source/spectralnorm.mec) | 0.055954 | 0.054125–0.109450 | 7.3 |

Build commands, compiler versions, source hashes, binary hashes, runtime environment settings, input pins, output hashes and UTC timestamps are retained in the adjacent JSON records.

Reproduce with the native build procedure and `--snapshot 20261223-05`, using the pinned compiler revision in [build.json](build.json). [Validation](validation.json) additionally retains one complete full-size check per program before the eight paired rounds.
