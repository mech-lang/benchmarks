# Apple M1 CPU qualification · 26 December 2026

All 14 small inputs produced the same output hashes on the resident and
native CPU paths. All three full N-body inputs exceeded the qualification
driver's compute-work allowance. The pilot below measures a shorter
problem. There is no Mech CPU/GPU portability score yet.

## What ran

| Primary source | Physical lines | Resident checks | Native checks | Largest absolute error |
| --- | ---: | ---: | ---: | ---: |
| N-body | 19 | 5/5 | 5/5 | 0 |
| MultiGrid | 63 | 3/3 | 3/3 | 2.35 × 10⁻¹⁷ or less |
| Online FP64 attention | 19 | 3/3 | 3/3 | 8.89 × 10⁻¹⁶ or less |
| Explicit-stack Quickhull | 47 | 3/3 | 3/3 | 0 |

Compare the [resident](resident.json) and [native](native.json) reports by
case, source hash and input hash. Each resident check publishes one turn.
Each native check includes ten timed calls after one warm-up. The runner
compares every output cell with the reference. The Rust driver also checks
every timed output against the warm-up outside the timer.

## N-body pilot

On [1,000 bodies for three steps](nbody-1000x3.json), all 3,000 final
coordinates matched the archived Futhark output exactly. Both programs
used the same FP64 inputs, one warm-up and 15 measured calls. The Mech
driver measured the checked Cranelift invocation. The Futhark sequential
C executable measured its main entry. Input generation and compilation
were outside both intervals.

| Execution path | Mean time | Relative standard error |
| --- | ---: | ---: |
| Mech native CPU | 104.302 ms | 0.044% |
| Futhark sequential C | 4.298 ms | 0.091% |

The ratio of means was **24.27×**. At this size Mech achieved 0.547
nominal GFLOP/s. Its driver used 82,690,048 bytes of peak RSS including
compilation and validation. Catalog creation took 24.65 ms, frontend
compilation 5.39 ms and native compilation 28.75 ms in this process.
A [25-step check](nbody-1000x25.json) also matched every coordinate.
These local results do not establish a comparison with the paper's
32-core or GPU implementations.

The [destination reduction](nbody-32x3.json) and [symmetric pair
table](symmetric-32x3.json) each matched Futhark on 32 bodies and three
steps. Their mean Mech times were 2.270 ms and 103.519 ms respectively
over 15 samples. This small diagnostic motivates investigating the cost
of constructing and gathering from the pair table. It does not isolate
any one operation.

## What blocked larger runs

| Full input | Steps | Outcome |
| --- | ---: | --- |
| [1,000 bodies](study-1k.json) | 100,000 | ComputeWork at block 2, local 5 |
| [10,000 bodies](study-10k.json) | 1,000 | ComputeWork at block 2, local 7 |
| [100,000 bodies](study-100k.json) | 10 | ComputeWork at block 2, local 10 |

All three used the same source and the archived position and mass
generators. The checked driver rejected further work at a limit of 10¹⁵.
The required value reports the charge at rejection. Total work
remains unknown. The runner skipped the reference simulation after each
rejection. No full-size timing or correctness result was recorded. The
next compiler investigation should trace the work charges through the
outer comprehension and its per-destination reductions alongside actual
allocation and execution costs.

Three deliberately separate variants show where the backends differ.

| Variant | Resident | Native CPU |
| --- | --- | --- |
| Symmetric N-body | [Unsupported control layout](resident-symmetric.json) | [5/5 passed](native-symmetric.json) |
| FP32 attention | [3/3 passed](resident-f32.json) | [Witness type mismatch](native-f32.json) |
| Recursive Quickhull | [3/3 passed](resident-recursive.json) | [Non-scalar recursion rejected](native-recursive.json) |

## Reproduction

* Mech `ba8bf111a52faa07043af77d70ff822cd262a5c6` on pre-Draft 16
  `a000f9ebf905c6c09029278ba8bb631d97698889`.
* Benchmark sources and runner `67317ab7f09b74eeddf366f8fa9079661cc46e23`.
  CFAL-bench `a49156d464b06840331629d88385d4777203b6e0`.
* Apple M1, eight physical cores, 8 GiB memory, macOS 27.2.1 arm64, AC
  power, default OS scheduling. No affinity or frequency pinning. The
  full-size admission probes ran during a separate build. All timed calls
  ran after that build completed.
* Rust 1.96.0-nightly (ec818fda3), Cargo release profile, Python 3.14.6,
  Futhark 0.27.1, Apple Clang 17.0.0. Report timestamps are UTC.
* The [campaign guide](../../README.md) gives the build, small-case and
  full-input commands. To reproduce each variant, select its name using
  `--kernel` and run once with `--resident` and once with `--samples 10`.
  Expected failures return nonzero. For the pilots run the following
  commands from the campaign directory with the same driver and CFAL paths.

```sh
python3 run.py --driver "$driver" --cfal "$cfal" --scale 1000 3 --samples 15
python3 run.py --driver "$driver" --cfal "$cfal" --scale 1000 25
python3 run.py --driver "$driver" --cfal "$cfal" --scale 32 3 --samples 15
python3 run.py --driver "$driver" --cfal "$cfal" --scale 32 3 --samples 15 --kernel nbody-symmetric
```
