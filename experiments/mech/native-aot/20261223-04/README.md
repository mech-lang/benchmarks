# Exact matrix column unrolling

[Compiler revision](https://github.com/mech-lang/mech/tree/9b7ddb045c0308d4c77613f2b45a11c0929b4198) · [Build commands and hashes](build.json) · [Process measurements](runs.json)

Eight serial rounds on an Apple M3 include process startup, file I/O and shutdown. Every complete output matched its expected bytes and hash. The [additional validation run](validation.json) passed 149 bounded input cases and ten full-size cases.

These observations are provisional and excluded from published rankings. The machine was on battery power at 2%, with a final battery warning and low power mode disabled. Repeated observations varied substantially. They are retained as measurements of these conditions, rather than evidence of a compiler speedup.

| Program | Median (s) | Range (s) | Median peak RSS (MiB) |
| --- | ---: | ---: | ---: |
| [binarytrees](../20261223-01/source/binarytrees.mec) | 0.336818 | 0.252661–0.454232 | 296.8 |
| [fannkuchredux](../20261223-02/source/fannkuchredux.mec) | 4.516694 | 4.455339–4.662147 | 6.2 |
| [fasta](../20261222-05/source/fasta.mec) | 1.184863 | 0.871913–1.434725 | 8.3 |
| [knucleotide](../20261222-05/source/knucleotide.mec) | 1.631115 | 1.485889–2.017787 | 191.0 |
| [mandelbrot](../20261223-02/source/mandelbrot.mec) | 0.472272 | 0.406926–0.613774 | 32.3 |
| [nbody](../20261223-02/source/nbody.mec) | 1.593953 | 1.399752–1.733863 | 1.6 |
| [pidigits](../20261222-05/source/pidigits.mec) | 0.443532 | 0.405119–0.488726 | 7.3 |
| [regexredux](../20261222-05/source/regexredux.mec) | 0.299608 | 0.242611–0.402901 | 326.9 |
| [revcomp](../20261222-05/source/revcomp.mec) | 0.399388 | 0.349348–0.422835 | 200.8 |
| [spectralnorm](../20261222-05/source/spectralnorm.mec) | 0.094469 | 0.080462–0.105226 | 7.3 |

## Compiler and source

All ten Mech sources are unchanged from the previous snapshot. The exact matrix kernel supports independent row groups of twelve, column unrolling, and compatible runtime chunk boundaries. Spectral Norm requests twelve rows and four columns per unrolled group. Each row retains its original floating-point accumulation order. The other nine native objects are byte-identical to the previous build.

The fixed-shape scheduler also accounts for constant operands when estimating register pressure. That optional scheduling path is not selected by these builds. No relaxed floating-point option is enabled.

## Reproduction

Follow the [native build procedure](../20261222-03/#reproduction) with the pinned revision and `--snapshot 20261223-04`. The build record contains every command, compiler environment setting, source hash, object hash and binary hash. The run record contains input pins, runtime environment settings, timestamps, wall time, CPU time, peak RSS and output hashes. All executions use the shared benchmark lock.
