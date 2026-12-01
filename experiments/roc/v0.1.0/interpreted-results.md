# Roc 0.1.0 interpreted benchmarks on Apple M3

The fastest column uses the lowest full-input median from three fresh Roc interpreter processes. The shortest column uses formatted, nonblank, noncomment Roc application lines among sources that passed the workload checks. Its runtime appears when that source has three full interpreter runs. Seconds include startup, preparation, execution, output and exit. The multiple is Roc time divided by Mech interpreted time.

| Workload | Fastest Roc · s | LOC | Roc / Mech | Shortest Roc · LOC | Time · s | Roc / Mech | Mech · s |
|---|---:|---:|---:|---:|---:|---:|---:|
| N-body | [664.4803](candidates/nbody-scalar-locals/full-interpreter/report.json) | [252](candidates/nbody-scalar-locals/source.roc) | 41.47× | [78](candidates/nbody-pair-fold/source.roc) | Pending | — | 16.0238 |
| Mandelbrot | Pending | — | — | [32](candidates/mandelbrot-packed-rows/source.roc) | Pending | — | 12.3044 |
| K-nucleotide | Pending | — | — | [98](candidates/knucleotide-record-fold/source.roc) | Pending | — | 0.6967 |
| Spectral norm | Pending | — | — | [28](candidates/spectralnorm-row-fold/source.roc) | Pending | — | 0.6171 |
| Reverse complement | Pending | — | — | [57](candidates/revcomp-chunks/source.roc) | Pending | — | 0.2948 |
| Fannkuch-redux | Pending | — | — | [43](candidates/fannkuchredux-prefix-lists/source.roc) | Pending | — | 61.8256 |
| FASTA | Pending | — | — | [64](candidates/fasta-buffered-lines/source.roc) | Pending | — | 19.2467 |
| Binary trees | [81.8857](candidates/binarytrees-process-workers/full-interpreter/report.json) | [81](candidates/binarytrees-process-workers/source.roc) | 8.18× | [30](candidates/binarytrees-iter/source.roc) | Pending | — | 10.0081 |
| Regex-redux | [1.0031](candidates/regexredux-native-library/full-interpreter/report.json) | [33](candidates/regexredux-native-library/source.roc) | 1.76× | [33](candidates/regexredux-native-library/source.roc) | [1.0031](candidates/regexredux-native-library/full-interpreter/report.json) | 1.76× | 0.5706 |
| Pi digits | [1.2159](candidates/pidigits-gmp/full-interpreter/report.json) | [39](candidates/pidigits-gmp/source.roc) | 2.71× | [39](candidates/pidigits-gmp/source.roc) | [1.2159](candidates/pidigits-gmp/full-interpreter/report.json) | 2.71× | 0.4480 |

For Regex-redux, counting all authored lines favors the [34-line implementation](candidates/regexredux-library/source.roc). Its [full interpreter run](candidates/regexredux-library/full-interpreter/report.json) ended before three successful samples.

Pi digits uses 39 lines of Roc and [101 lines of custom bindings](candidates/pidigits-gmp/toolchain.json) (140 authored lines total).

Regex-redux uses 33 lines of Roc and [82 lines of custom bindings](candidates/regexredux-native-library/toolchain.json) (115 authored lines total).

[Mech interpreted reference measurements](https://github.com/mech-lang/benchmarks/blob/57272952e3214b45591e13df7d3a009fa85b0407/experiments/mech/interpreted-whole-process-v1/run-v1/report.json) · [All qualified variants and individual observations](optimization-audit.json)
