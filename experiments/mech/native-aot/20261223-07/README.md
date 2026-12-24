# Mech native AOT on Apple M3

Each median covers eight full-size runs on AC power. Program order and which executable ran first in each pair alternated between rounds. The shared timing lock allowed one process at a time. All 149 bounded cases passed. Every measured process returned the expected status, output length and SHA-256 digest. The [replacement measurements](../20261223-08/) supersede these samples. All three FASTA builds here omitted the required floating-point setting, so their timings are excluded from the rankings and public history.

The [whole-process runs](runs.json) start before process launch and end after exit. They include startup, input, computation, output and shutdown. Verification happens afterward. The [execution runs](execution-runs.json) use separate timing builds and an internal monotonic clock. Both windows include reading standard input and writing the answer.

| Program | Whole process (s) | Range (s) | Execution (s) | Range (s) | Peak RSS (MiB)¹ |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Binary trees](../20261223-01/source/binarytrees.mec) | 0.156205 | 0.153963–0.158776 | 0.140350 | 0.138670–0.158011 | 295.6 |
| [Fannkuch-redux](../20261223-02/source/fannkuchredux.mec) | 1.333470 | 1.313102–1.376362 | 1.332274 | 1.318979–1.385485 | 2.3 |
| [FASTA](../20261222-05/source/fasta.mec) | 0.305677 | 0.303817–0.318920 | 0.289791 | 0.287492–0.313055 | 4.4 |
| [K-nucleotide](../20261222-05/source/knucleotide.mec) | 0.431223 | 0.411543–0.439271 | 0.417143 | 0.407128–0.473415 | 191.1 |
| [Mandelbrot](../20261223-02/source/mandelbrot.mec) | 0.183416 | 0.181846–0.184227 | 0.169908 | 0.168282–0.180875 | 32.3 |
| [N-body](../20261223-02/source/nbody.mec) | 0.991858 | 0.985594–1.050210 | 0.977506 | 0.977138–1.036993 | 1.6 |
| [Pi digits](../20261222-05/source/pidigits.mec) | 0.279149 | 0.276127–0.280783 | 0.264585 | 0.264427–0.269850 | 3.4 |
| [Regex-redux](../20261222-05/source/regexredux.mec) | 0.127622 | 0.124605–0.130120 | 0.113271 | 0.111964–0.170989 | 324.3 |
| [Reverse complement](../20261222-05/source/revcomp.mec) | 0.082066 | 0.080451–0.083361 | 0.066154 | 0.065315–0.082617 | 196.3 |
| [Spectral norm](../20261222-05/source/spectralnorm.mec) | 0.046835 | 0.042357–0.047624 | 0.033162 | 0.032962–0.046219 | 3.5 |

¹ Median peak resident memory of the uninstrumented processes.

## Compiler changes

All ten Mech source files match the [preceding AC run](../20261223-06/). Only the N-body and spectral norm workload objects changed. The table shows whole-process medians across runs. Each difference includes variation between sessions.

| Program | Previous (s) | Current (s) | Previous / current |
| --- | ---: | ---: | ---: |
| N-body | 1.049273 | 0.991858 | 1.058× |
| Spectral norm | 0.056042 | 0.046835 | 1.197× |

The [SIMD lowering](https://github.com/mech-lang/mech/commit/ba8bfcdb7888691d171d8e7a394cf5e6b9b7b28c) exposes identical multiplicands from a known vector lane to the AArch64 backend. This enables indexed multiplication without reordering floating-point operations. N-body retained identical energy outputs and all 30 state values at [eight checkpoints](nbody-state-check.json) through 50 million steps. Set `MECH_DUMP_STATE=1` when running the two builds separately to check these values outside the timed trials.

The [matrix lowering](https://github.com/mech-lang/mech/commit/ac1e2721b2432f16e164040dfe17def5d7c00d68) reuses a neighboring row pair’s coefficients only when integer polynomial analysis proves an exact constant shift and the invocation passes range checks. The final partial group can reuse a vector loop entirely within its assigned rows. Spectral norm uses 16 rows and an unroll factor of two. The accumulation order is unchanged.

Eight Rust-hosted executables now link the generated application’s declared runtime features in a separate Cargo build. This keeps compiler-only dependencies out of application startup. The [runtime feature fix](https://github.com/mech-lang/mech/commit/12a3ea1853f92c6c5c6016dc94943c30087d663b) gates an unused conversion helper with its callers.

## Measurement and reproduction

The standalone Cranelift executables run without a managed launcher. The [timing hosts](execution-build.json) link the same workload objects and time compiled entry through output completion. Sequence hosts construct their worker pools before entry. The grid host launches workers inside the timed window. N-body initializes the state before starting the clock.

Use the [native build procedure](../20261222-03/#reproduction) with the [pinned compiler](https://github.com/mech-lang/mech/tree/ac1e2721b2432f16e164040dfe17def5d7c00d68) and Python 3.11 or newer. The [build record](build.json) preserves commands, settings and hashes. The [validation record](validation.json) includes one extra full-size check per program before the eight paired rounds.

```sh
python3 tools/qualification/mech_aot_build.py "$MECH" "$BUILD" --snapshot 20261223-07
python3 tools/qualification/mech_aot_run.py "$BUILD" "$VALIDATION" --samples 8 --input-dir "$INPUTS"
python3 tools/qualification/mech_aot_execution.py "$BUILD" "$PROBES"
python3 tools/qualification/mech_aot_execution_run.py "$BUILD" "$PROBES" "$VALIDATION" "$INPUTS" execution.json --samples 8
```

Each timing window uses fresh processes. Subtracting the two medians cannot isolate startup cost. The raw records preserve timestamps and the first or second position in each pair. The per-language commands reproduce the measurement boundaries independently.

## Short programs

The [compact cohort](compact/runs.json) covers seven workloads. Five programs retain the October source bytes. Fannkuch-redux uses a signed checksum and handles the empty permutation. Mandelbrot retains the iteration state between steps. The [second cohort](short/runs.json) tests four additional implementations under the same compiler, workload and eight-process protocol. Each candidate has its own build record, source digest and samples.

Fastest selects the lowest whole-process median. Fewest LOC selects the smallest normalized application, breaking ties by median time. Earlier eligible programs remain in the pool. Differences between programs with distinct source hashes measure both source and compiler changes. The earlier 20-line N-body program remains the shortest selection because both later 20-line measurements took longer.
