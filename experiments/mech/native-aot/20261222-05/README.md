# Native Mech with ordered file output and grouped allocations

This [compiler build](https://github.com/mech-lang/mech/tree/51a39af823c274e64d86a4717156d5272ca3d592) produced all ten standalone applications. The [build record](build.json) includes the commands and hashes. The [timing record](runs.json) contains five serial rounds on an Apple M3, including process launch, standard I/O and shutdown. All 50 full-size outputs and 149 additional input checks passed. The managed launcher is outside this measurement. Battery operation and variable file-write time make the results provisional. They are excluded from rankings.

| Program | Median (s) |
| --- | ---: |
| [binarytrees](source/binarytrees.mec) | 0.288948 |
| [fannkuchredux](source/fannkuchredux.mec) | 1.550614 |
| [fasta](source/fasta.mec) | 0.414822 |
| [knucleotide](source/knucleotide.mec) | 0.496515 |
| [mandelbrot](source/mandelbrot.mec) | 0.223687 |
| [nbody](source/nbody.mec) | 1.021978 |
| [pidigits](source/pidigits.mec) | 0.280480 |
| [regexredux](source/regexredux.mec) | 0.133828 |
| [revcomp](source/revcomp.mec) | 0.201475 |
| [spectralnorm](source/spectralnorm.mec) | 0.080426 |

Reverse Complement opts into a bounded pipeline for distinct regular files. It can read the next record while the previous result is written. It can hold two records and consume additional input before a write failure is reported. Pipes remain synchronous. In Binary Trees, small constructors expose groups of allocations with the same layout. The compiler reserves each group once. Each node still receives a unique slot and the program traverses the complete tree. Work is divided into 16 ranges where possible.

## Matched measurements

The [separate series](matched.json) alternates the order of variants over four rounds per program. Original uses the [second snapshot](../20261222-02/) executable. Final uses the executable and settings above. The middle column isolates the changes described below. All columns report whole-process medians in seconds. Mandelbrot has an identical executable in both snapshots and was omitted. A dash indicates no intermediate configuration was needed.

| Program | Original | Intermediate | Final |
| --- | ---: | ---: | ---: |
| binarytrees | 0.314292 | 0.294958 | 0.292399 |
| fannkuchredux | 2.032447 | 2.133811 | 1.549275 |
| fasta | 1.178948 | 1.176410 | 0.425302 |
| knucleotide | 0.553062 | 0.541995 | 0.505348 |
| nbody | 1.042647 | 1.044607 | 1.029786 |
| pidigits | 0.279384 | — | 0.281688 |
| regexredux | 0.137002 | — | 0.132073 |
| revcomp | 0.245755 | 0.238996 | 0.204704 |
| spectralnorm | 0.094907 | 0.085019 | 0.081077 |

- FASTA uses the same source across all three columns. The intermediate build disables parallel block scheduling with `MECH_CONTROL_SCAN_BLOCKS=0` at emission.
- Reverse Complement uses the final binary with read-ahead disabled in the middle column. K-nucleotide uses the final binary with the original four partitions there.
- Binary Trees, Fannkuch Redux, N-body and Spectral Norm use the original sources, compilation options and process settings with the new compiler in the middle column. The final column includes source or scheduling changes.
- Pi Digits and Regex Redux retain the original sources and settings in both builds.

Follow the [reproduction instructions](../20261222-03/#reproduction) with the compiler revision linked above and `--snapshot 20261222-05`. The runner enables read-ahead for this snapshot. The matched series is a separate diagnostic using the same inputs, arguments and output checks. It is excluded from the five-round medians.
