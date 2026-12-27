# Apple M1 qualification

[Local speeds](mech.md) · [Published speeds](published-relative.md) · [CPU/GPU portability](scorecard.md)

[Full M1 comparison](nbody-m1.md) · [N-body CSV](nbody-m1.csv) · [CPU adapters](../../m1/README.md)

**Mech = 1.000×.** Divide Mech seconds by the other implementation's seconds.
Values above one indicate higher throughput than Mech. Each ratio compares
the same machine, worker count, problem size and numerical contract.
The original run logs preserve their historical derived fields. The reports
and CSV files compute the current ratios directly from elapsed time.
The [local CSV](local-ratios.csv) links each ratio to the underlying observations.
The [published CSV](scores.csv) keeps the study's separate portability metric.

The machine was an eight-core Apple M1 on AC power running macOS 27.2.1.
The tools were Futhark 0.27.1, rustc 1.96.0-nightly (ec818fda3), and Python
3.14.6. Mech starts at `a000f9ebf9`, before Draft 16, with the driver and
compiler changes on `codex/parallel-array-languages` through `9922f7cb21` for the optimized FP32 programs.
The stream change is `bf06ce4069`. Driver hashes identify the builds used as
the experiment progressed. The [study programs](https://github.com/diku-dk/CFAL-bench/tree/v2026-06-16)
are pinned to `a49156d464b06840331629d88385d4777203b6e0`.

## Why the N-body result changed

On four workers, Mech led Futhark in both full runs at each size.
The [per-call table](mech.md) gives the original and repeated measurements.
The [M1 comparison](nbody-m1.md) gives ratios of mean times for each language.
The original SIMD schedule groups sources. The new schedule groups destinations.

The [short four-worker control](dest-1k-3.json) gave **Futhark 1.107× Mech**
in strict mode over 35 warm calls of only three steps each. The full-run
advantage does not extend to every call length. The current host creates
and joins workers each step. A persistent worker pool is worth testing
separately to quantify dispatch cost.

The [five-body control](five.json) rebuilds the optimized Benchmark Game
entries from benchmarks revision `a3d0430e`. Its ten fixed pairs fit a small
state. We alternated run order, discarded one warm-up per implementation,
checked both printed energies on every run and compared seven-run median
process times, including startup and output. Futhark scored **0.940× Mech**.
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

## Optimized single-worker programs

[Single-worker measurements](mech.md#optimized-single-worker-cpu-programs)
compare the same inputs with the pinned Futhark C entry. Each full case
uses one warm-up followed by two measured calls. The smaller paired timings
use 15 calls. The raw records include every time and the relative standard
error. Treat small differences cautiously, especially in the shorter runs.
Each record includes the machine-code hash and validation result alongside
the measured times.

**Attention** uses the [fixed-shape compiler](../../packed.py) for two
8 × 8 output tiles, specializing the shared dimensions to the feature
width and the number of keys. The compiler checks every product term and
the published cell order in the scalar IR. It keeps the accumulators in
FP32 vector registers, using the batched backend's ordered multiply-add
contract. On arm64 the two objects each contain 16 vector fused
multiply-add instructions in the inner loop. The compiler also emits four
scalar row loops from Mech. They select a maximum, evaluate the shifted
exponential, sum in order and divide. A [Rust host](../../attention-tiles/worker.rs)
packs the panels, schedules tiles and copies the live result. All that work
is timed. The intermediate scores occupy eight rows, with a second buffer
for the packed weights. Scratch grows linearly in the key count.

The [nonuniform control](packed.json) compares all 65,536 output cells
within the FP32 tolerance of 2e−6. Small cases include a large change in
maximum and incomplete tiles. The [full study inputs](packed-full.json)
come from `mk_input` and contain all ones. We check the input hashes, run
the same generated operations and require every output bit to agree with
both the exact unit result and the corresponding `main64` or `main128` entry.
These are manually scheduled CPU tiles. The compiler does not yet derive
the schedule from [the row-at-a-time program](../../attention-f32.mec).

**MultiGrid** uses [separable restriction and interpolation](../../multigrid-periodic.mec).
Each pass changes one axis. The residual omits face contributions with zero
coefficient and smoothing omits corners. A periodic neighbor pair needs one
remainder. These source changes alter FP64 grouping, so the tests compare
residuals numerically. The [small control](optimized-compact.json) retains
the earlier `mgSAC` comparison. The [full 256³ grids](grid-full.json) use
`mgNAS` as selected by the release's `MG/futhark/job.sh`. The [binary driver](../../grid.py)
validates the artifact and decoded object before linking. Its [worker](../../grid_worker.rs)
receives the unmodified cube from the archived generator. The two 256³
inputs require about 940 MB of live compact payload. Class C has eight times
as many cells. Its checked call exceeded the output limit and the full
compact working set including input copies would exceed this M1's 8 GB.
It remains unscored.

**Quickhull** uses [a depth-first partition](../../quickhull-partition.mec).
It retains the winning area in the scan, partitions before queuing children,
visits the left edge immediately and saves only pending right edges.
Empty and singleton branches have direct paths. The [compact controls](optimized-compact.json)
check every one-based hull index against the release on circle, rectangle
and quadratic inputs. The square, collinear and split examples exercise edge
conditions. The quadratic case still copies pending candidates and an expanding
output row. The full 100-million-point inputs remain unscored.

The compact calls use experimental standalone objects with a concrete heap.
They do not establish ordinary checked execution under the same resource
budget, transactional publication, GPU performance or automatic scheduling.

## Earlier compiler paths

[Full input probes](qualification.json) cover all 13 datasets on the checked
native driver, plus one GPU admission check per program. The Quickhull inputs
use the archived generator with a [portable random sequence](../../points_rng.c).
Each 100-million-point file matched its published MD5 checksum.

| Workload | Full checked CPU result | Other CPU evidence |
|---|---|---|
| N-body | All three exhausted the 10¹⁵ work allowance | Full streamed SIMD runs above |
| MultiGrid | A and B required 2,281,701,736 temporary bytes. C required 134,217,728 output cells against a 100,000,000 limit. | Compact A and B above, plus four iterations at side 16 |
| Quickhull | All three requested 6,400,000,000 output bytes against a 2 GiB limit | Three distributions with 1,024 points each |
| Attention | All four FP32 runs timed out at 90 seconds each | FP32 tiled runs above and an earlier FP64 compact control |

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
python3 "$mech/scripts/test-packed-f32.py" "$f"
python3 compact.py --driver "$d" --mech "$mech" --cfal "$cfal" --output "$out/optimized-compact.json"
python3 packed.py --driver "$f" --cfal "$cfal" --output "$out/packed.json"
python3 run.py --driver "$d" --output "$out/native.json"
python3 run.py --driver "$d" --resident --output "$out/resident.json"
python3 run.py --driver "$d" --kernel attention-f32 --output "$out/native-f32.json"
python3 run.py --driver "$d" --kernel attention-f32 --resident --output "$out/resident-f32.json"

python3 five.py --mech "$mech" --driver "$f" --output "$out/five.json"
python3 local.py --driver "$d" --cfal "$cfal" --samples 15 --output "$out/local.json"
python3 compact.py --driver "$d" --mech "$mech" --cfal "$cfal" --samples 15 --output "$out/compact.json" \
  nbody-cells nbody-reduction multigrid quickhull-compact attention-scalar-exp
python3 fused.py --driver "$f" --cfal "$cfal" --schedule source --threads 1 4 --samples 25 --output "$out/fused.json"
python3 fused.py --driver "$f" --cfal "$cfal" --schedule destination --threads 1 4 --samples 35 --output "$out/destinations.json"
python3 fused.py --driver "$f" --cfal "$cfal" --schedule symmetric --samples 35 --output "$out/symmetric.json"
python3 multicore.py --driver "$f" --cfal "$cfal" --scale 1000 3 --samples 25 --profile strict fast --output "$out/multi-1k-3.json"
python3 multicore.py --driver "$f" --cfal "$cfal" --schedule destination --scale 1000 3 --samples 35 --profile strict fast --output "$out/dest-1k-3.json"
```

Full inputs can require gigabytes of disk space and several minutes per
workload. Each full N-body command runs the reference and Mech sequentially.

```sh
python3 packed.py --driver "$f" --cfal "$cfal" --samples 2 --full --output "$out/packed-full.json"
python3 grid.py --driver "$d" --cfal "$cfal" --mech "$mech" --output "$out/grid-full.json" A B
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
