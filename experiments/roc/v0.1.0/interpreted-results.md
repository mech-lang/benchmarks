# Roc 0.1.0 interpreted benchmarks on Apple M3

The fastest column uses the lowest full-input median from three fresh Roc interpreter processes. The shortest column uses formatted, nonblank, noncomment Roc application lines among sources that passed the workload checks. Its runtime appears when that source has three full interpreter runs. Seconds include startup, preparation, execution, output and exit. The multiple is Roc time divided by Mech interpreted time.

| Workload | Fastest Roc · s | LOC | Roc / Mech | Shortest Roc · LOC | Time · s | Roc / Mech | Mech · s |
|---|---:|---:|---:|---:|---:|---:|---:|
| N-body | [664.4803](candidates/nbody-scalar-locals/full-interpreter/report.json) | [252](candidates/nbody-scalar-locals/source.roc) | 41.47× | [86](candidates/nbody-concise/source.roc) | Pending | — | 16.0238 |
| Mandelbrot | Pending | — | — | [48](candidates/mandelbrot-concise/source.roc) | Pending | — | 12.3044 |
| K-nucleotide | Pending | — | — | [127](candidates/knucleotide-concise/source.roc) | Pending | — | 0.6967 |
| Spectral norm | Pending | — | — | [55](candidates/spectralnorm-concise/source.roc) | Pending | — | 0.6171 |
| Reverse complement | Pending | — | — | [61](candidates/revcomp-translation-map/source.roc) | Pending | — | 0.2948 |
| Fannkuch-redux | Pending | — | — | [81](candidates/fannkuchredux-concise/source.roc) | Pending | — | 61.8256 |
| FASTA | Pending | — | — | [73](candidates/fasta-concise/source.roc) | Pending | — | 19.2467 |
| Binary trees | [81.8857](candidates/binarytrees-process-workers/full-interpreter/report.json) | [81](candidates/binarytrees-process-workers/source.roc) | 8.18× | [43](candidates/binarytrees-uniform-box/source.roc) | Pending | — | 10.0081 |
| Regex-redux | [1.0031](candidates/regexredux-native-library/full-interpreter/report.json) | [33](candidates/regexredux-native-library/source.roc) | 1.76× | [33](candidates/regexredux-native-library/source.roc) | [1.0031](candidates/regexredux-native-library/full-interpreter/report.json) | 1.76× | 0.5706 |
| Pi digits | Pending | — | — | [207](candidates/pidigits-concise/source.roc) | Pending | — | 0.4480 |

Regex-redux uses 33 lines of Roc with [82 additional lines of authored platform bindings](candidates/regexredux-native-library/toolchain.json).

[Mech interpreted reference measurements](https://github.com/mech-lang/benchmarks/blob/57272952e3214b45591e13df7d3a009fa85b0407/experiments/mech/interpreted-whole-process-v1/run-v1/report.json) · [All qualified variants and individual observations](optimization-audit.json)
