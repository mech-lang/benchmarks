# Mech AOT on Apple M3

The [release build](build.json) uses [Mech b65a5c4230](https://github.com/mech-lang/mech/tree/b65a5c4230ac59c4ca4122a96ca37c4176a45390). The ten programs passed all 149 cases in the bounded test suite. Each full-size median below covers 12 serial launches, including process startup, input, computation, output and shutdown. The machine ran on AC power with Low Power Mode off. Compilation, input preparation and output verification were outside the timed interval. Measurements include all observations. The harness ran independent controls between trials and reversed workload order on alternate rounds.

| Program and source | N | Median | Executable bytes |
| --- | ---: | ---: | ---: |
| [Binary Trees](source/binarytrees.mec) | 21 | 0.095574 s | 790,832 |
| [Fannkuch Redux](../20261223-02/source/fannkuchredux.mec) | 12 | 0.680828 s | 568,048 |
| [FASTA](../20261223-07/short/source/fasta.mec) | 25,000,000 | 0.125561 s | 567,792 |
| [K-nucleotide](../20261222-05/source/knucleotide.mec) | 25,000,000 | 0.424043 s | 2,508,944 |
| [Mandelbrot](../20261223-02/source/mandelbrot.mec) | 16,000 | 0.183139 s | 34,096 |
| [N-body](../20261223-02/source/nbody.mec) | 50,000,000 | 0.990308 s | 34,096 |
| [Pi Digits](../20261222-05/source/pidigits.mec) | 10,000 | 0.227310 s | 499,472 |
| [Regex Redux](../20261222-05/source/regexredux.mec) | 5,000,000 | 0.126576 s | 2,492,400 |
| [Reverse Complement](../20261222-05/source/revcomp.mec) | 25,000,000 | 0.079750 s | 2,492,448 |
| [Spectral Norm](../20261222-05/source/spectralnorm.mec) | 5,500 | 0.047717 s | 2,508,960 |

For input-driven programs, N is the size argument to the FASTA generator. The [observations](runs.json) include launch arguments, runtime settings, input and output digests, power checks and tool versions. These experimental measurements are separate from catalogue admission.

## Changes and attribution

The compiler packs independent bounded counters, shortens byte-selection dependencies and stores groups of compact references together. The runtime schedules independent ranges on demand, keeps ordered reductions and uses high limbs to certify exact integer quotients. A separate Binary Trees source revision groups independent reads and expands one more constructor level.

The matched trials compare the [previous build](../20261223-08/build.json) with [this release](build.json) under the same whole-process timing boundary. Binary Trees includes a third build linking the original source with the new compiler and runtime. Each trial starts a new process. The order alternates for two builds and cycles through all six permutations for three. The [stage observations](stages.json) retain every measured Mech duration.

| Change | Previous | New | Speedup | Runs per build |
| --- | ---: | ---: | ---: | ---: |
| Fannkuch Redux · same source | 1.338312 s | 0.679439 s | 1.970× | 8 |
| Pi Digits · same source | 0.278142 s | 0.229985 s | 1.209× | 8 |
| Binary Trees · same source | 0.154455 s | 0.106605 s | 1.449× | 12 |
| Binary Trees · source and grain on the new compiler | 0.106605 s | 0.095293 s | 1.119× | 12 |
| Binary Trees · combined | 0.154455 s | 0.095293 s | 1.621× | 12 |

The unchanged Binary Trees program isolates compiler and runtime changes. The last two rows also account for the source revision. FASTA uses the existing short program. Its [separate study](../../fasta-ordered-scan-v1/README.md) isolates the scan and output changes. The required `MECH_CONTROL_EXACT_FLOAT_COMPARE=0` was enforced. Its object contains 12 floating-point divide instructions and 60 floating-point comparison instructions, counted statically.

See the [legality arguments, fallbacks and regression checks](legality.md) and the [compiler changes](https://github.com/mech-lang/mech/compare/ac1e2721b2432f16e164040dfe17def5d7c00d68...b65a5c4230ac59c4ca4122a96ca37c4176a45390).

## Process profiles

Six separate runs per build collected process counters on exit. These measurements compare the previous and current programs, including the source change for Binary Trees. The columns show the two medians in that order. Cycles and instructions cover all threads.

| Program | Instructions (billions) | Cycles (billions) | Peak physical footprint (MB) |
| --- | ---: | ---: | ---: |
| Fannkuch Redux | 187.716 → 68.113 | 32.150 → 16.568 | 1.47 → 1.47 |
| Pi Digits | 4.121 → 3.500 | 1.006 → 0.823 | 2.51 → 2.82 |
| Binary Trees | 15.147 → 7.267 | 2.790 → 1.673 | 308.14 → 310.04 |

## Reproduction

Use the pinned Mech checkout, cached Cargo dependencies, Homebrew GMP and macOS command-line tools. Set `MECH` to the clean compiler checkout. Set `BUILD` to an unused absolute path. Run from the suite root.

```sh
python3 tools/qualification/mech_aot_build.py "$MECH" "$BUILD" --snapshot 20261224-01
python3 tools/qualification/mech_aot_run.py "$BUILD" "$BUILD/runs.json" --samples 12
python3 experiments/mech/native-aot/20261224-01/verify.py
```

To archive a new run, use a fresh cohort name with `record_mech_aot.py "$BUILD" "$MECH" "$COHORT" --snapshot 20261224-01 --fast-only --trials 12`. Invoke it first with `--freeze` after building and before measuring, then without `--freeze` after the run.

The last command in the code block verifies the archived release and stage measurements without running new trials. To reproduce the control build, emit the previous Binary Trees source with the new compiler using the recipe in `stages.json`. Use the same application runtime and link command as the current build in a separate output directory. For profiles, build [the macOS counter reader](counters.c) with `cc -O2 -o counters counters.c` and run `./counters /path/to/app N new-output-file`. Validate each output before interpreting the counters.
