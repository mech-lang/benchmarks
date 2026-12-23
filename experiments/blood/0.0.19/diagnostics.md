# Blood native performance checks

These measurements are **unranked**. Each Blood duration is the median of four separate runs on an Apple M3 on battery power. The Mech AOT and Rust columns use the fastest retained median for each workload from the [reference catalog](https://github.com/mech-lang/benchmarks/blob/79caded15d911052ca266c24794394c99ac97378/data/benchmarks.json), measured on AC power. Ratios divide the Blood time by each reference time. Lower is faster.

Each process includes startup, all input and output, and shutdown. Compilation and validation took place outside the interval. All [48 process records](native-v1/diagnostics.json) passed output checks. No observations from this series enter the rankings. The source preview on the website shows a separate single validation run per program.

| Workload | Compact LOC | Optimized LOC | Blood (s) | Mech AOT (s) | × Mech AOT | Rust (s) | × Rust |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [N-body](source/fast/nbody.blood) | [81](source/compact/nbody.blood) | 102 | 1.1792 | 1.0395 | 1.134× | 1.0880 | 1.084× |
| [Mandelbrot](source/fast/mandelbrot.blood) | [31](source/compact/mandelbrot.blood) | 60 | 0.2323 | 0.4422 | 0.525× | 0.4225 | 0.550× |
| [K-nucleotide](source/fast/knucleotide.blood) | [53](source/compact/knucleotide.blood) | 127 | 0.7476 | 0.5138 | 1.455× | 0.5548 | 1.348× |
| [Spectral norm](source/fast/spectralnorm.blood) | [43](source/compact/spectralnorm.blood) | 69 | 0.0636 | 0.0861 | 0.739× | 0.0864 | 0.737× |
| [Reverse complement](source/fast/revcomp.blood) | [54](source/compact/revcomp.blood) | 108 | 0.1750 | 0.1229 | 1.424× | 0.1140 | 1.535× |
| [Fannkuch-redux](source/fast/fannkuchredux.blood) | [42](source/compact/fannkuchredux.blood) | 146 | 1.6012 | 1.7025 | 0.941× | 1.7426 | 0.919× |
| [FASTA](source/fast/fasta.blood) | [41](source/compact/fasta.blood) | 174 | 0.6356 | 0.5412 | 1.175× | 0.5633 | 1.128× |
| [Binary trees](source/fast/binarytrees.blood) | [39](source/compact/binarytrees.blood) | 85 | 0.2097 | 0.3944 | 0.532× | 0.3610 | 0.581× |
| [Regex-redux](source/fast/regexredux.blood) | [37](source/compact/regexredux.blood) | 67 | 0.2481 | 0.4896 | 0.507× | 0.4695 | 0.528× |
| [Pi digits](source/fast/pidigits.blood) | [37](source/compact/pidigits.blood) | 64 | 0.3888 | 0.2901 | 1.341× | 0.3031 | 1.283× |

## I/O changes

The [original programs](https://github.com/mech-lang/benchmarks/tree/7d642b3bfc4fefbccc0a52092a239e6645eebcd4/experiments/blood/0.0.19/source/fast) were rebuilt with the same Blood release and optimization flags. Each pair ran in alternating order. The remaining eight workloads ran four times in alternating forward and reverse order. All processes ran serially.

| Workload | Revision | Seconds | × Mech AOT | × Rust | User CPU (s) | Peak RSS (MB) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Reverse complement | Before | 0.2298 | 1.871× | 2.017× | 0.0521 | 382.2 |
| Reverse complement | After | 0.1750 | 1.424× | 1.535× | 0.0218 | 256.0 |
| FASTA | Before | 0.7463 | 1.379× | 1.325× | 0.6055 | 1.9 |
| FASTA | After | 0.6356 | 1.175× | 1.128× | 0.4971 | 1.9 |

Reverse complement reserves space from the input file size when available, reuses the consumed prefix for the current record and compacts full rows with SIMD. FASTA unrolls four successive draws while keeping one linear congruential generator step per base and binary search over the unscaled cumulative probabilities.

## Mandelbrot interior tests

A separate [paired check](native-v1/mandelbrot-interior.json) kept the four-lane SIMD operations, parallel rows, escape checks every five iterations and 50-iteration limit. The second build removed only the block from `let quarter` up to `let limit` in [pixels](source/fast/mandelbrot.blood). This block recognizes groups of four points inside the main cardioid or the period-two bulb. It can mark those groups as inside immediately.

| Blood build | Median seconds | × Mech AOT | × Rust |
| --- | ---: | ---: | ---: |
| With interior tests | 0.2286 | 0.517× | 0.541× |
| Without interior tests | 0.6290 | 1.422× | 1.489× |

Four pairs ran serially in alternating order on battery power. All eight 16,000 × 16,000 bitmaps matched the reference SHA-256. Both medians include all four runs. The interior tests yielded a 2.75× speedup in Blood. The retained Mech AOT and Rust sources do not use these tests, so the comparison includes an algorithmic difference.
