# Bounded references and checked byte encoding

The [compiler](https://github.com/mech-lang/mech/tree/885c0cbfdbb3232232de07a8c8c43d54478aca35) narrows reference fields when every arena using the record layout has a checked capacity that fits a 32-bit handle. Binary Trees expresses that limit in a shared capacity function. Each record has its own storage and the tree is traversed in full.

K-nucleotide retains the [same source](../20261222-05/source/knucleotide.mec). Its record reader uses a vectorized translation table on AArch64 and resumes scalar checking on the first exceptional vector. A valid code of 255 still works. The [earlier thin text reader](https://github.com/mech-lang/mech/commit/c0bdb34916aa34cbf820e12b002f5fc086136f04) uses the same approach.

The [build record](build.json) and [raw observations](runs.json) cover five serial rounds on an Apple M3. Each timing includes launch, I/O and termination in the standalone source-native host. Peak RSS is the median of each process's peak resident memory. All 149 additional input checks and all 50 full-size outputs passed. The machine ran on battery power with variable file-write times. These observations are provisional and excluded from rankings.

| Program | Median (s) | Peak RSS (MiB) |
| --- | ---: | ---: |
| [binarytrees](source/binarytrees.mec) | 0.259909 | 298.6 |
| [fannkuchredux](../20261222-05/source/fannkuchredux.mec) | 1.598383 | 6.2 |
| [fasta](../20261222-05/source/fasta.mec) | 0.458422 | 8.3 |
| [knucleotide](../20261222-05/source/knucleotide.mec) | 0.464032 | 194.8 |
| [mandelbrot](../20261222-05/source/mandelbrot.mec) | 0.228026 | 32.3 |
| [nbody](../20261222-05/source/nbody.mec) | 1.032971 | 1.6 |
| [pidigits](../20261222-05/source/pidigits.mec) | 0.282112 | 7.3 |
| [regexredux](../20261222-05/source/regexredux.mec) | 0.137938 | 326.0 |
| [revcomp](../20261222-05/source/revcomp.mec) | 0.235678 | 200.8 |
| [spectralnorm](../20261222-05/source/spectralnorm.mec) | 0.079912 | 7.2 |

Use the [reproduction instructions](../20261222-03/#reproduction) with this compiler revision and `--snapshot 20261222-06`. Nine sources and every launch setting match the [previous build](../20261222-05/). The runner enables ordered file read-ahead for Reverse Complement.

## Controlled measurements

The [paired observations](matched.json) come from six separate rounds per variant on the same inputs as the main run. The previous binaries are from [20261222-05](../20261222-05/). The order of execution is recorded by each process start time.

| Program | Variant | Median (s) | Peak RSS (MiB) |
| --- | --- | ---: | ---: |
| Binary Trees | Previous | 0.287593 | 601.47 |
| Binary Trees | Wide handles | 0.287386 | 600.45 |
| Binary Trees | Narrow handles | 0.254348 | 298.59 |
| K-nucleotide | Previous | 0.507004 | 194.65 |
| K-nucleotide | Vector translation | 0.463156 | 195.41 |

To reproduce the wide control, change the upper bound in `Capacity` from 4294967295 to 4294967296. The actual allocation count stays the same. K-nucleotide uses identical Mech source and identical generated application object code in both runs. The change is in the linked record reader. The separately linked diagnostic executable and the main run have distinct binary hashes.
