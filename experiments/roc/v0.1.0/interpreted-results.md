# Roc 0.1.0 interpreted benchmarks on Apple M3

Each Roc time is the lowest median among the completed three-run cohorts for that workload. Both interpreters include startup, source preparation, execution, output and shutdown. The multiple is Roc seconds divided by Mech interpreted seconds.

| Workload | Roc interpreted (s) | Mech interpreted (s) | Roc / Mech | Roc implementation |
|---|---:|---:|---:|---|
| N-body | Pending | 16.0238 | — | — |
| Mandelbrot | Pending | 12.3044 | — | — |
| K-nucleotide | Pending | 0.6967 | — | — |
| Spectral norm | Pending | 0.6171 | — | — |
| Reverse complement | Pending | 0.2948 | — | — |
| Fannkuch-redux | Pending | 61.8256 | — | — |
| FASTA | Pending | 19.2467 | — | — |
| Binary trees | [81.8857](candidates/binarytrees-process-workers/full-interpreter/report.json) | 10.0081 | 8.18× | [binarytrees-process-workers](candidates/binarytrees-process-workers/source.roc) |
| Regex-redux | [1.0031](candidates/regexredux-native-library/full-interpreter/report.json) | 0.5706 | 1.76× | [regexredux-native-library](candidates/regexredux-native-library/source.roc) |
| Pi digits | Pending | 0.4480 | — | — |

[Mech interpreted reference measurements](https://github.com/mech-lang/benchmarks/blob/57272952e3214b45591e13df7d3a009fa85b0407/experiments/mech/interpreted-whole-process-v1/run-v1/report.json) · [All qualified variants and individual observations](optimization-audit.json)
