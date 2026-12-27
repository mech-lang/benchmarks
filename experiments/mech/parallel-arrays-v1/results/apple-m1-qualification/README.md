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
The [coverage table](../../README.md#what-ran-on-the-apple-m1) counts each
full dataset once, regardless of the number of runs, languages or schedules.
Futhark provides the reference for this experiment. The
[hand-optimized CPU runs](../apple-m1-baselines/comparison.md) use their
own matched inputs. There are no local GPU timings.

The machine was an eight-core Apple M1 on AC power running macOS 27.2.1.
The tools were Futhark 0.27.1, rustc 1.96.0-nightly (ec818fda3), and Python
3.14.6. Mech starts at `a000f9ebf9`, before Draft 16, with the driver and
compiler changes on `codex/parallel-array-languages`. Revision `9922f7cb21` built
the manual FP32 program. The final automatic runs use the array AOT profile from Mech revision `e237b45b7c`.
The stream change is `bf06ce4069`. Driver hashes identify the builds used as
the experiment progressed. The [study programs](https://github.com/diku-dk/CFAL-bench/tree/v2026-06-16)
are pinned to `a49156d464b06840331629d88385d4777203b6e0`.

## Compiler-generated schedules

The automatic rows use [nbody.mec](../../nbody.mec) and
[attention-f32.mec](../../attention-f32.mec) unchanged. The only
specialization inputs are the matrix shapes and worker count. All tile
sizes, packing, calls and per-step coordination come from the compiler.
The [harness](../../array_cpu.py) consumes its ABI. The common standalone
host allocates buffers, starts the team, times calls and checks repeated
outputs. Neither program depends on handwritten scheduling code.

We measured two cold four-worker N-body calls per dataset in opposite
size orders. The first build predates the final FP32 packing changes.
Each pair has matching Cranelift object hashes. The [N-body comparison](nbody-m1.md)
uses the means of the two automatic calls, separate from earlier manual
schedules. Every position is checked against a fresh Futhark multicore run.
The automatic stream keeps the source fold in order, packs eight
destinations per tile, and exchanges snapshot buffers at each step.
Extra lanes in a partial tile can never enter the source fold.

The [separate N-body repeat](array-nbody-recheck.json) tests the schedule
change on all three full sizes. We regenerated the pinned CFAL inputs and
ran the manual, automatic, automatic and manual versions in that order,
with four workers and one cold call per process. Each call must reproduce
the archived native objects for its schedule and the exact hash of every
final position from the Futhark reference. These runs compare two Mech
schedules only. They do not change any cross-language score.

At 1,000 bodies the generated schedule took 8.1% less time in the first
comparison and 6.2% less in the repeat. At 10,000 and 100,000 bodies the
lead changed hands. The means differed by less than 1.5% in both rounds.
With just two calls per schedule in each round, the larger cases show
similar performance without a clear winner.

The [single-worker FP32 control](array-attention.json) uses a fresh
Futhark C run on nonuniform data. The [four full inputs](array-attention-full.json)
use fresh Mech measurements with the two earlier Futhark C samples per
dataset from [the manual run](packed-full.json). We regenerated the data
and matched the host, worker count, Futhark source, input hashes and
output hashes before reusing those samples. Use the default full command
below to time both implementations afresh. Add
`--reuse-reference results/apple-m1-qualification/packed-full.json`
on the same M1 to repeat the recorded comparison.

We [repeated](array-recheck.json) all Attention cases with a relative
standard error above 3% on either schedule. Only 16,384 × 128 qualified.
The [repeat harness](../../compare_schedules.py) uses the original
drivers and compares the native object hashes with the archive. It runs
manual, automatic, automatic, manual in sequence. Each batch warms once
and measures three calls. The table keeps this comparison separate from
the original two calls per schedule. Both compute the same exact result.

Counts for the old schedules include packing, tile and step dispatch,
worker coordination and output assembly. They exclude ABI declarations,
I/O, tests, timers, build drivers and alternative schedules. The old
N-body path used 20 Mech and 84 Rust lines. Attention used 6 Mech and
64 Rust lines. The two new programs contain 19 and 15 Mech lines.
The historical workers are available at benchmarks revision `6cf445a5`.

## Why the N-body result changed

On four workers, Mech led Futhark in both full runs at each size.
The [per-call table](mech.md) gives the original and repeated measurements.
The [M1 comparison](nbody-m1.md) gives ratios of mean times for each language.
The original SIMD schedule groups sources. The new schedule groups destinations.

The short control runs 1,000 bodies for three steps. With four workers,
Futhark scored [1.032× over 35 warm calls](array-1k-3.json) and
[0.950× over 350](array-1k-3-repeat.json) against the generated schedule.
Mech's relative standard error fell from 3.49% to 1.36%. Both batches
matched all 3,000 reference coordinates. The timings decline within the
first batch and the ranking changes, so these short calls have no clear
winner. The [earlier manual host](dest-1k-3.json) created and joined workers
at each step. The generated schedule keeps a worker team for the call.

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
* [Destination SIMD](legacy-kernels/nbody-destinations.mec) instead holds eight
  destinations, broadcasts one source position and mass, and accumulates
  independently in each lane. Each destination still sees the same sources
  in the same order. There is no horizontal reduction. The Apple ARM64
  objects contain vector square roots and divides. The recorded strict
  objects have no counted fused multiply-add instructions.
* [Symmetric SIMD](../../nbody-symmetric-tile.mec) reuses distances across
  two four-body blocks. Updating both endpoints requires more packing and
  coordination. This single-worker [short control](symmetric.json) did
  less pair arithmetic but ran slower than destination SIMD.

The [source and symmetric controls](../../fused_worker.rs) still use the
separate [integration kernel](../../nbody-step.mec). Those controls and
the old destination schedule require complete tiles. The automatic
schedule supports partial tiles. All of these are standalone calls with
linear scratch storage and one final result.

### Timing and validation

Four workers per side use the same CFAL-generated positions, signed masses,
zero initial velocity, FP64 softening and update order. Futhark multicore
reports entry time with `--num-threads 4 -t`. Each Mech timer covers packing,
worker creation, synchronization, both kernels and final output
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
the published cell order in the earlier fixed-shape scalar IR. The
array path instead proves the products in the original tensor graph. It keeps the accumulators in
FP32 vector registers, using the batched backend's ordered multiply-add
contract. On arm64 the two objects each contain 16 vector fused
multiply-add instructions in the inner loop. The compiler also emits four
scalar row loops from Mech. They select a maximum, evaluate the shifted
exponential, sum in order and divide. The generated entry packs the
panels, schedules tiles and copies the live result. All that work
is timed. The intermediate scores occupy eight rows, with a second buffer
for the packed weights. Scratch grows linearly in the key count.

The [nonuniform control](packed.json) compares all 65,536 output cells
within the FP32 tolerance of 2e−6. Small cases include a large change in
maximum and incomplete tiles. The [full study inputs](packed-full.json)
come from `mk_input` and contain all ones. We check the input hashes, run
the same generated operations and require every output bit to agree with
both the exact unit result and the corresponding `main64` or `main128` entry.
The original manual and automatic programs agree on the archived
inputs and on the mixed and nonuniform controls.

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
It remains unscored against Futhark. The [NAS comparison](../apple-m1-baselines/README.md)
uses a lower-memory Mech stencil.

**Quickhull** uses [a depth-first partition](../../quickhull-partition.mec).
It retains the winning area in the scan, partitions before queuing children,
visits the left edge immediately and saves only pending right edges.
Empty and singleton branches have direct paths. The [compact controls](optimized-compact.json)
check every one-based hull index against the release on circle, rectangle
and quadratic inputs. The square, collinear and split examples exercise edge
conditions. The quadratic case still copies pending candidates and an expanding
output row. The full 100-million-point inputs remain unscored against
Futhark. The [PBBS comparison](../apple-m1-baselines/README.md) uses
separate frames for large partitions.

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

The standalone planner proves a stable source snapshot and disjoint
destination writes, and admits only the supported pure graphs. A future
resident path must also account for intervening observations and effects. Shapes determine tile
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
python3 "$mech/scripts/test-array-aot.py" "$f"
python3 compact.py --driver "$d" --mech "$mech" --cfal "$cfal" --output "$out/optimized-compact.json"
python3 packed.py --driver "$f" --cfal "$cfal" --output "$out/array-attention.json"
python3 run.py --driver "$d" --output "$out/native.json"
python3 run.py --driver "$d" --resident --output "$out/resident.json"
python3 run.py --driver "$d" --kernel attention-f32 --output "$out/native-f32.json"
python3 run.py --driver "$d" --kernel attention-f32 --resident --output "$out/resident-f32.json"

python3 five.py --mech "$mech" --driver "$f" --output "$out/five.json"
python3 local.py --driver "$d" --cfal "$cfal" --samples 15 --output "$out/local.json"
python3 compact.py --driver "$d" --mech "$mech" --cfal "$cfal" --samples 15 --output "$out/compact.json" \
  nbody-cells nbody-reduction multigrid quickhull-compact attention-scalar-exp
python3 fused.py --driver "$f" --cfal "$cfal" --schedule source --threads 1 4 --samples 25 --output "$out/fused.json"
python3 fused.py --driver "$f" --cfal "$cfal" --schedule auto --threads 1 --samples 35 --output "$out/array-control.json"
python3 fused.py --driver "$f" --cfal "$cfal" --schedule symmetric --samples 35 --output "$out/symmetric.json"
python3 multicore.py --driver "$f" --cfal "$cfal" --schedule source --scale 1000 3 --samples 25 --profile strict fast --output "$out/multi-1k-3.json"
python3 multicore.py --driver "$f" --cfal "$cfal" --schedule auto --scale 1000 3 --samples 35 --output "$out/array-1k-3.json"
python3 multicore.py --driver "$f" --cfal "$cfal" --schedule auto --scale 1000 3 --samples 350 --output "$out/array-1k-3-repeat.json"
```

Full inputs can require gigabytes of disk space and several minutes per
workload. Each full N-body command runs the reference and Mech sequentially.

```sh
python3 packed.py --driver "$f" --cfal "$cfal" --samples 2 --full --output "$out/array-attention-full.json"
python3 grid.py --driver "$d" --cfal "$cfal" --mech "$mech" --output "$out/grid-full.json" A B
python3 qualify.py --driver "$d" --cfal "$cfal" --timeout 90 --output "$out/qualification.json" mg quickhull nbody attention
for n in 1000 10000 100000; do
  steps=$((100000000000 / n / n))
  python3 multicore.py --driver "$f" --cfal "$cfal" --threads 4 --schedule source \
    --scale "$n" "$steps" --output "$out/multi-$((n / 1000))k.json"
done
for n in 1000 10000 100000; do
  steps=$((100000000000 / n / n))
  python3 multicore.py --driver "$f" --cfal "$cfal" --threads 4 --schedule auto \
    --scale "$n" "$steps" --output "$out/array-first-$n.json"
done
for n in 100000 10000 1000; do
  steps=$((100000000000 / n / n))
  python3 multicore.py --driver "$f" --cfal "$cfal" --threads 4 --schedule auto \
    --scale "$n" "$steps" --output "$out/array-$n.json"
done
python3 scorecard.py "$out"
```

To repeat the two schedule comparisons, supply a checkout of benchmarks revision
`6cf445a5` at `$previous` and its original Mech `9922f7cb21` driver at
`$old_driver`. Both checks verify native objects against the archive.
The Attention check additionally requires the recorded driver hashes.
Use a copy of the archived results for report regeneration because the
comparisons need the matching manual and automatic measurements.

```sh
repeat="$(mktemp -d)"
cp results/apple-m1-qualification/*.json "$repeat/"
python3 compare_schedules.py --previous "$previous/experiments/mech/parallel-arrays-v1" \
  --previous-driver "$old_driver" --driver "$f" --results "$repeat" \
  --output "$repeat/array-recheck.json"
python3 compare_schedules.py --previous "$previous/experiments/mech/parallel-arrays-v1" \
  --previous-driver "$old_driver" --driver "$f" --results "$repeat" \
  --nbody "$cfal" --output "$repeat/array-nbody-recheck.json"
python3 scorecard.py "$repeat"
```

The optional rounding experiment writes a diagnostic and exits nonzero on
a failed comparison. Regenerate the reports to include this row.

```sh
python3 multicore.py --driver "$f" --cfal "$cfal" --threads 4 --schedule source \
  --scale 100000 10 --profile fast --output "$out/multi-100k-fast.json"
python3 scorecard.py "$out"
```
