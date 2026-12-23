# Mech native AOT

Each median includes four complete processes on an Apple M3 on 22 December 2026. The runs include startup and standard I/O. Compilation took place offline. All 40 full-size outputs matched the expected bytes. Measurements on battery power remain provisional and are excluded from rankings.

The [source-native compiler](https://github.com/mech-lang/mech/tree/b801b47926565aa02c85ae5b0811bbd6688df600) uses Cranelift and the standalone process host. These measurements exclude the managed launcher. The [build record](build.json) identifies the compiler, link commands, sources and binaries. The [run record](runs.json) contains individual observations and additional input checks.

Mech passed 130 of 149 additional input checks. K-nucleotide failed 8 of 14 and Reverse complement failed 11 of 61 on missing or differently delimited records, comments, preambles and line endings.

| Program | Median (s) |
| --- | ---: |
| [binarytrees](source/binarytrees.mec) | 0.413737 |
| [fannkuchredux](source/fannkuchredux.mec) | 2.053169 |
| [fasta](source/fasta.mec) | 1.327136 |
| [knucleotide](source/knucleotide.mec) | 0.595148 |
| [mandelbrot](source/mandelbrot.mec) | 0.219325 |
| [nbody](source/nbody.mec) | 1.046640 |
| [pidigits](source/pidigits.mec) | 0.280762 |
| [regexredux](source/regexredux.mec) | 0.541964 |
| [revcomp](source/revcomp.mec) | 0.397719 |
| [spectralnorm](source/spectralnorm.mec) | 0.094399 |
