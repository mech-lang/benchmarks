# Apple M1 qualification

[Local speeds](mech.md) · [Published speeds](published-relative.md) · [CPU/GPU portability](scorecard.md)

We timed each implementation against Futhark on the same machine. A score of
1.000× is parity. Divide Futhark time by Mech time. The
[local CSV](local-ratios.csv) links each ratio to the underlying observations.
The [published CSV](scores.csv) uses the study's optimized baselines instead.

The machine was an eight-core Apple M1 on AC power running macOS 27.2.1.
The tools were Futhark 0.27.1, rustc 1.96.0-nightly (ec818fda3), and Python
3.14.6. Mech starts at `a000f9ebf9`, before Draft 16, with the driver and
compiler changes on `codex/parallel-array-languages` through `b5d40bd5c3`.
The stream change is `bf06ce4069`. Driver hashes identify the builds used as
the experiment progressed. The [study programs](https://github.com/diku-dk/CFAL-bench/tree/v2026-06-16)
are pinned to `a49156d464b06840331629d88385d4777203b6e0`.

## Why the N-body result changed

Mech led in both full runs at each of the three sizes on four CPU workers.
The table shows Mech speed with Futhark at 1.000×. The original SIMD
schedule groups sources, and the new schedule groups destinations.

| Bodies | Steps | Original | New | New, repeated |
|---:|---:|---:|---:|---:|
| 1,000 | 100,000 | 0.657× | 1.150× | 1.210× |
| 10,000 | 1,000 | 0.727× | 1.447× | 1.409× |
| 100,000 | 10 | 0.766× | 1.414× | 1.421× |

The [short four-worker control](dest-1k-3.json) scored **0.903× Futhark**
in strict mode over 35 warm calls of only three steps each. The full-run
advantage does not extend to every call length. The current host creates
and joins workers each step. A persistent worker pool is worth testing
separately to quantify dispatch cost.

The [five-body control](five.json) rebuilds the optimized Benchmark Game
entries from benchmarks revision `a3d0430e`. Its ten fixed pairs fit a small
state. We alternated run order, discarded one warm-up per implementation,
checked both printed energies on every run and compared seven-run median
process times, including startup and output. Mech scored **1.064× Futhark**.
That comparison has different inputs, arithmetic and timing boundaries from
the study.

All three study sizes require 100 billion ordered interactions. The
[ordinary program](../../nbody.mec) expresses a reduction for each destination.
The first pilot used the general checked native driver. The standalone
experiments use the Benchmark Game compiler's fused FP64 Cranelift backend
and a new stream entry. It advances selected inputs on each iteration and
keeps the other inputs fixed. It checks the extent and overflow before
writing any state. This avoids a function call per interaction and a global
pair table.

* [Source SIMD](../../nbody-tile.mec) processes eight sources for a single
  destination and combines their contributions in order.
* [Destination SIMD](../../nbody-destinations.mec) instead holds eight
  destinations, broadcasts one source position and mass, and accumulates
  independently in each lane. Each destination still sees the same sources
  in the same order. There is no horizontal reduction. The Apple ARM64
  objects contain vector square roots and divides. The recorded strict
  objects have no counted fused multiply-add instructions.
* [Symmetric SIMD](../../nbody-symmetric-tile.mec) reuses distances across
  two four-body blocks. Updating both endpoints requires more packing and
  coordination. This single-worker [short control](symmetric.json) did
  less pair arithmetic but ran slower than destination SIMD.

The [Rust host](../../fused_worker.rs) packs data, assigns tiles to workers,
waits for them to finish reading the snapshot, and calls the
[Mech integration kernel](../../nbody-step.mec). Mech generates the force
and integration arithmetic. The host manually chooses the schedule. It
requires a multiple of eight bodies. Scratch storage scales linearly.
These are standalone calls with no transactional publication between steps.
Automatic lowering of the original dynamic program remains open.

### Timing and validation

Four workers per side use the same CFAL-generated positions, signed masses,
zero initial velocity, FP64 softening and update order. Futhark multicore
reports entry time with `--num-threads 4 -t`. Each Mech timer covers packing,
worker creation and joins on every step, both kernels and final output
assembly. Both exclude compilation, process startup, file I/O and checks.
Each full comparison runs Futhark first. We took one cold observation per
side for each schedule and repeated destination SIMD with a rebuilt driver
in reverse size order. The Rust host's invalid-length test buffer grew from
52 to 56 words outside the timer for the symmetric control. The two emitted
destination kernel objects have identical hashes across runs. These
exploratory observations do not establish
statistical confidence or portability.

We compare every returned position. Strict CPU runs have zero maximum
absolute error and matching serialized output hashes. The optional fast
profile enables algebraic powers, FMA contraction, square simplification,
state packing and region scheduling. On the [100,000-body source schedule](multi-100k-fast.json)
the first mismatch was at cell 33. The result exceeded the absolute and
relative tolerance of 1e−12 and has no speed score. All full comparisons
in the speed table use strict arithmetic. The short controls report fast
and strict separately.

## Other compiler paths

[Full input probes](qualification.json) cover all 13 datasets on the checked
native driver, plus one GPU admission check per program. The Quickhull inputs
use the archived generator with a [portable random sequence](../../points_rng.c).
Each 100-million-point file matched its published MD5 checksum.

| Workload | Full checked CPU result | Other CPU evidence |
|---|---|---|
| N-body | All three exhausted the 10¹⁵ work allowance | Full streamed SIMD runs above |
| MultiGrid | A and B required 2,281,701,736 temporary bytes. C required 134,217,728 output cells against a 100,000,000 limit. | Four iterations at side 16 |
| Quickhull | All three requested 6,400,000,000 output bytes against a 2 GiB limit | Three distributions with 1,024 points each |
| Attention | All four FP32 runs timed out at 90 seconds each | Nonuniform 1,024 × 64 inputs, FP32 checked and FP64 compact control |

The GPU path rejected FP64 or dynamic schemas during lowering. There is no
GPU elapsed time or paired Mech score. The Apple M1 CPU results cannot be
combined with the paper's EPYC and A30 measurements.

[Checked calls](local.json) run the general compiler. [Compact calls](compact.json)
use the PolyBench standalone object path with concrete input shapes. We
also decoded and recompiled the bytecode, checked the object hash and
input layout, and checked outputs from warm-up and measured calls. The
checked [FP32 attention program](../../attention-f32.mec) widens scores only
to find their maximum with the available scalar fold. The selected maximum
is cast back to FP32 before subtraction. Products, exponentiation,
normalization and output remain FP32. The compact attention control widens
the Futhark source to FP64 and compares it
with [FP64 Mech](../../attention-scalar-exp.mec). Its ratio does not measure
the study's FP32 attention workload. The small Quickhull circle result is
close to parity with substantial timing variation. See the raw samples and
relative standard errors before interpreting small differences.

The compiler changes admit matching-width matrix operations, row access,
elementwise `exp` and packed FP32 row blocks. The pre-change
probes capture [FP32](f32-before.json), [row access](row-before.json) and
[exp](exp-before.json) failures. A separate [resident failure](resident-row-before.json)
occurred for known-width rows read from a snapshot. Its selection kernel
already budgets actual work, including dense results. The comprehension
now recognizes that accounting. Compare [native](native.json) and
[resident](resident.json) controls, including the separate [FP32 native](native-f32.json)
and [FP32 resident](resident-f32.json) cases.

## What the type system could contribute

The [Draft 16 evaluator measurements](https://github.com/mech-lang/mech/blob/9b107971d10e5e5006f0fbefdabb61043cf94664/docs/design/measurements/draft16.md)
reduce 1,080 arithmetic planning operations to one for matching rows while
still executing all lanes. They also show bounded effect storage reuse.
The native runs here use the earlier compiler. They isolate the schedule
change and provide no estimate of a Draft 16 speedup.

To select this schedule automatically, the compiler needs evidence that
the input snapshot is stable, each destination owns its writes, and no
observation or effect requires a different order. Shapes determine tile
extent and tail handling. Effects and dependencies determine where a
barrier or publication must remain. Reassociation and contraction require
a separate numerical contract. A useful test would compile the same source
with and without those proofs and compare generated code, timings and
observations, including a failed update.

## Reproduce

Start in the directory containing sibling `mech`, `benchmarks` and
`CFAL-bench` checkouts. Use the [pinned release and setup](../../README.md).
The five-body control also needs the git objects for benchmarks revision
`a3d0430e`. Keep the Rust toolchain on PATH for worker builds. Write new
records to a fresh directory to preserve the archived measurements.

```sh
mech="$PWD/mech"
cfal="$PWD/CFAL-bench"
out="$(mktemp -d)"
(cd "$mech" && cargo build --locked --release -p mech-gpu --no-default-features \
  --features canonical-native-program --example polybench_qualification --example fused_qualification)
d="$mech/target/release/examples/polybench_qualification"
f="$mech/target/release/examples/fused_qualification"
cd benchmarks/experiments/mech/parallel-arrays-v1
python3 -m unittest
python3 "$mech/scripts/test-fused-stream.py" "$f"
python3 run.py --driver "$d" --output "$out/native.json"
python3 run.py --driver "$d" --resident --output "$out/resident.json"
python3 run.py --driver "$d" --kernel attention-f32 --output "$out/native-f32.json"
python3 run.py --driver "$d" --kernel attention-f32 --resident --output "$out/resident-f32.json"

python3 five.py --mech "$mech" --driver "$f" --output "$out/five.json"
python3 local.py --driver "$d" --cfal "$cfal" --samples 15 --output "$out/local.json"
python3 compact.py --driver "$d" --mech "$mech" --cfal "$cfal" --samples 15 --output "$out/compact.json"
python3 fused.py --driver "$f" --cfal "$cfal" --schedule source --threads 1 4 --samples 25 --output "$out/fused.json"
python3 fused.py --driver "$f" --cfal "$cfal" --schedule destination --threads 1 4 --samples 35 --output "$out/destinations.json"
python3 fused.py --driver "$f" --cfal "$cfal" --schedule symmetric --samples 35 --output "$out/symmetric.json"
python3 multicore.py --driver "$f" --cfal "$cfal" --scale 1000 3 --samples 25 --profile strict fast --output "$out/multi-1k-3.json"
python3 multicore.py --driver "$f" --cfal "$cfal" --schedule destination --scale 1000 3 --samples 35 --profile strict fast --output "$out/dest-1k-3.json"
```

Full inputs can require gigabytes of disk space and several minutes per
workload. Each full N-body command runs the reference and Mech sequentially.

```sh
python3 qualify.py --driver "$d" --cfal "$cfal" --timeout 90 --output "$out/qualification.json" mg quickhull nbody attention
for n in 1000 10000 100000; do
  steps=$((100000000000 / n / n))
  python3 multicore.py --driver "$f" --cfal "$cfal" --threads 4 --schedule source \
    --scale "$n" "$steps" --output "$out/multi-$((n / 1000))k.json"
done
for n in 100000 10000 1000; do
  steps=$((100000000000 / n / n))
  python3 multicore.py --driver "$f" --cfal "$cfal" --threads 4 --schedule destination \
    --scale "$n" "$steps" --output "$out/dest-$n.json"
done
for n in 1000 10000 100000; do
  steps=$((100000000000 / n / n))
  python3 multicore.py --driver "$f" --cfal "$cfal" --threads 4 --schedule destination \
    --scale "$n" "$steps" --output "$out/repeat-$n.json"
done
python3 scorecard.py "$out"
```

The optional rounding experiment writes a diagnostic and exits nonzero on
a failed comparison. Regenerate the reports to include this row.

```sh
python3 multicore.py --driver "$f" --cfal "$cfal" --threads 4 --schedule source \
  --scale 100000 10 --profile fast --output "$out/multi-100k-fast.json"
python3 scorecard.py "$out"
```
