# Mech native AOT

Each median includes four complete processes on an Apple M3 on 22 December 2026. The runs include startup and standard I/O. Compilation took place offline. All 40 full-size outputs matched the expected bytes. Measurements on battery power remain provisional and are excluded from rankings.

The [source-native compiler](https://github.com/mech-lang/mech/tree/b94b00a55b8b10968c038b6ebf652f9908bfd7cc) uses Cranelift and the standalone process host. These measurements exclude the managed launcher. The [build record](build.json) identifies the compiler, link commands, sources and binaries. The [run record](runs.json) contains individual observations and additional input checks.

Mech passed 149 of 149 additional input checks.

| Program | Median (s) |
| --- | ---: |
| [binarytrees](source/binarytrees.mec) | 0.311963 |
| [fannkuchredux](source/fannkuchredux.mec) | 2.048960 |
| [fasta](source/fasta.mec) | 1.238925 |
| [knucleotide](source/knucleotide.mec) | 0.541523 |
| [mandelbrot](source/mandelbrot.mec) | 0.217922 |
| [nbody](source/nbody.mec) | 1.047756 |
| [pidigits](source/pidigits.mec) | 0.282297 |
| [regexredux](source/regexredux.mec) | 0.137090 |
| [revcomp](source/revcomp.mec) | 0.321971 |
| [spectralnorm](source/spectralnorm.mec) | 0.096637 |
