# Mech on Apple M1 after Draft 16

The [later MultiGrid repeat](../apple-m1-grid-transfers/README.md) keeps
the same program and adds paired compiler comparisons on A and B.

Mech finished sooner in **10 of 13** single-worker cases. All outputs
passed the checks below. The Mech source and compiler changes reduced
the largest live array payload by **38.6%**, from **5.19 GiB**
to **3.19 GiB** on Class C. The input occupies another 1 GiB.
Mech ran 6.00× faster on Class C in this repeat with less swapping.
MultiGrid still trails NAS Fortran.

[Ratios](ratios.csv) · [Recompiled objects](objects.json) · [Earlier language and paper comparisons](../apple-m1-full/README.md) · [Multicore and GPU attention](../apple-m1-attention-draft16/README.md)

## One CPU worker

Mech is 1×. Each ratio is the native mean time divided by the Mech mean
time on the same input. A control at 1.10× took 10% longer. This is an
exploratory repeat on one 8 GiB Apple M1 on AC power. The number of calls
is too small to establish confidence intervals or reproduce the paper's
sampling protocol.

| Program | Input | Control | Mech | Control time / Mech time |
|---|---|---|---:|---:|
| N-body | 1000 | strict C | 1.000× | 1.941× |
| N-body | 10000 | strict C | 1.000× | 1.984× |
| N-body | 100000 | strict C | 1.000× | 1.954× |
| Attention | 16384x64 | tiled C | 1.000× | 1.085× |
| Attention | 32768x64 | tiled C | 1.000× | 1.096× |
| Attention | 16384x128 | tiled C | 1.000× | 1.126× |
| Attention | 8192x128 | tiled C | 1.000× | 1.101× |
| Quickhull | circle | PBBS C++ | 1.000× | 1.942× |
| Quickhull | rectangle | PBBS C++ | 1.000× | 1.675× |
| Quickhull | quadratic | PBBS C++ | 1.000× | 2.980× |
| MultiGrid | A | NAS Fortran | 1.000× | 0.146× |
| MultiGrid | B | NAS Fortran | 1.000× | 0.129× |
| MultiGrid | C | NAS Fortran | 1.000× | 0.137× |

[N-body](nbody.json) uses [the uniform-mass source](../../nbody-openmp.mec)
and one complete trajectory per side. Final positions matched strict C
byte for byte. The fast-math build previously diverged on the two longer
trajectories. [Attention](attention.json) uses the [FP32 source](../../attention-f32.mec)
on uniform inputs and three calls after warmup. The maximum absolute
difference was 6.56e-07 against a limit of 2e-6.

[Quickhull](quickhull.json) uses the [packed source](../../quickhull-packed.mec)
with 16 expanded traversal frames and a dynamic stack for deeper calls.
The same object returned every PBBS index in order for all three clouds
of 100 million points. Each side ran once after warmup. The machine
swapped during the quadratic case. [MultiGrid](multigrid.json) ran
one call per side without an added warmup. The NAS initializer ran first
to supply the exact input. Other programs alternate the starting side
across cases. Compilation, linking and input generation are outside the
entry timers. No native executable was changed for this replay.

The first ten measurements used [the first fusion compiler](https://github.com/mech-lang/mech/commit/5afae7394684ccdfef0c54221f9b608f112debe0).
The three MultiGrid cases used [the storage changes](https://github.com/mech-lang/mech/commit/c989bd4b1f7d486a4e3177a4385f6c3625fc022a).
Recompiling all distinct Mech objects with the latter revision reproduced
the timed machine code byte for byte. The CSV records each timed revision.
The other languages retain their earlier measurements and separate controls.

## What changed in MultiGrid

The [original](../../multigrid.mec) pushed the largest residual onto a
concatenated stack and copied it back out. The [revised source](../../multigrid-compact.mec)
carries that array separately. Only smaller levels enter the stack.
The stencil, periodic indexing, interpolation, restriction and the grouping
of floating-point operations are unchanged. Earlier handwritten versions
changed the arithmetic order on some inputs. This report keeps those
measurements in the [earlier comparison](../apple-m1-full/README.md).

[Original full runs](multigrid-original.json) · [Revised full runs](multigrid.json) · [Controlled builds and residuals](grid-controls.json)

| Class | Grid | Cycles | Earlier peak | Revised peak | Earlier Mech time / revised Mech time | NAS / earlier | NAS / revised |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 256³ | 4 | 672 MiB | 408 MiB | 1.36× | 0.107× | 0.146× |
| B | 256³ | 20 | 672 MiB | 408 MiB | 1.43× | 0.091× | 0.129× |
| C | 512³ | 20 | 5,312 MiB | 3,264 MiB | 6.00× | 0.017× | 0.137× |

Each Mech residual matched its earlier FP64 bits. NAS passed its own
verification and all Mech residuals were within 1e-8 relative error
of NAS. The solver returns the RMS residual. These full runs cannot
compare intermediate arrays. Both ratios against NAS use freshly timed
controls. The direct Mech comparison isolates differences in Mech time
from changes in the control, though machine load can still vary.

Peak payload counts live Mech allocations. It excludes input storage,
allocator slack and other process memory. The system reported **129.00 GiB**
of swap-outs during the first Class C comparison and **4.13 GiB**
during the second. These counts include input generation, compilation,
both executables and other activity on the machine. Treat the Class C
time difference as sensitive to memory pressure.

### Separating the changes

The same Class A input and four cycles give the following peak live
payloads. All four runs produced the same FP64 residual. The separate
compiler with only the ordinary finite-matrix check used 1,056 MiB.
The numbers below exclude the 128 MiB input.

| Mech source | First compiler with grid fusion | Compiler with storage reuse |
|---|---:|---:|
| Original | 672 MiB | 544 MiB |
| Smaller stack | 512 MiB | 408 MiB |

The [grid planner](https://github.com/mech-lang/mech/blob/c989bd4b1f7d486a4e3177a4385f6c3625fc022a/hosts/gpu/src/native_artifact/program/compact/grid_fusion.rs) derives translations from
integer operations on the cursor and checks the actual range and shapes.
It reuses the same producer at the same displacement, keeping each
addition in source order. On a six-map chain the [finite check proof](https://github.com/mech-lang/mech/blob/c989bd4b1f7d486a4e3177a4385f6c3625fc022a/hosts/gpu/src/native_artifact/program/compact/grid_fusion/checks.rs)
can cover 16 or 17 source checks with one remaining check per output.
The complete traversal and the propagation of nonfinite operands through
addition, subtraction and multiplication justify the removal. An operation
that could mask an invalid input blocks the proof.

The [storage pass](https://github.com/mech-lang/mech/blob/c989bd4b1f7d486a4e3177a4385f6c3625fc022a/hosts/gpu/src/native_artifact/program/compact/grid_fusion/reuse.rs) requires a dead input,
exclusive ownership, disjoint spans and a successful input magnitude
check covering every intermediate before writing. A pointwise use needs
no extra plane. For shifted reads the compiler holds four output planes
until all earlier values they replace have had their last read. A failed
precondition preserves ordinary checked execution. The compiler checks
no program or function names, benchmark dimensions or coefficient lists.

## Metal coverage

The [grid controls](grid-controls.json) compare 48 combinations of
asymmetric or mixed-scale data, sides 4 through 128 and 1, 2, 4 or 7 cycles.
Both sources produced exactly the original checked residual on CPU and
with Metal offload, including a separate full Class A run. Each hybrid
version dispatched 2,520 kernels in the small controls and 116 in Class A.
The CPU runs the cycle and the operations outside the admitted maps.
The compact heap excludes the Metal bridge's device buffers.

[Eight N-body controls](metal-streams.json) compare the two Mech sources
at 17, 128 and 1,000 bodies. Their CPU and Metal position arrays matched
byte for byte. The tests include zero turns, signed weights, nonuniform
inputs and rejection of an invalid extent, NaN and overflow without
publishing output. On this M1, Mech implements checked finite binary64
operations with integer Metal instructions. A separate test found zero
mismatches in 332,800 operation checks. These results establish coverage
on the tested cases. N-body full trajectories and the larger NAS classes
have no GPU performance comparison here.

## Reproduction

Use the [baseline setup](../apple-m1-baselines/README.md) for the pinned CFAL
checkout, the same compilers and the instrumented native executables.
The [attention setup](../apple-m1-attention-draft16/README.md) builds
`attention/flash` with three timed calls. The other controls come from
`baseline_cpu.py`. Keep the PBBS `gen_points` beside `hull`. This replay
requires matching executable and input hashes. A changed compiler, SDK or
binary should be recorded as a new experiment.

From this experiment directory, use an absolute path in `mech` for a
clean compiler checkout. The release profile below limits the compiler
host's build footprint on the 8 GB machine. The native program objects
are emitted separately by Cranelift.

```bash
build_drivers() (
  cd "$1" || exit 1
  opts=(--locked --release -p mech-gpu --no-default-features --features canonical-native-program -j 3)
  for pkg in mech-engine mech-runtime mech-stdlib mech-compute mech-build mech-gpu mech-terminal mech-math
  do
    opts+=(--config "profile.release.package.$pkg.opt-level=0")
    opts+=(--config "profile.release.package.$pkg.codegen-units=256")
  done
  cargo build "${opts[@]}" --example polybench_qualification --example fused_qualification
)
build_drivers "$mech"
out=$(mktemp -d)
nas="$native/multigrid/fortran/bin"
python3 draft16_suite.py nbody --mech "$mech" --work "$out" --native "$native/nbody"
python3 draft16_suite.py attention --mech "$mech" --work "$out" --native "$teams/attention"
python3 draft16_suite.py quickhull --mech "$mech" --work "$out" --native "$native/quickhull"
python3 draft16_suite.py multigrid --source multigrid-compact --mech "$mech" --work "$out" --native "$nas"
python3 draft16_report.py "$out" --recompile "$mech"
```

For the independent control, build the same drivers in a second checkout
of [the checked compiler](https://github.com/mech-lang/mech/commit/8edd9ab0252934832c452f865a1bdd01de88cbda)
and set `checked` to its path. Use `earlier` for the
[first fusion build](https://github.com/mech-lang/mech/commit/5afae7394684ccdfef0c54221f9b608f112debe0).
The following comparison includes the original source and the lower-memory
source on both compiler versions. It requires Metal.

```bash
build_drivers "$checked"
build_drivers "$earlier"
python3 draft16_suite.py multigrid --mech "$earlier" --work "$out/before" --native "$nas"
cp "$out/before/multigrid.json" "$out/multigrid-original.json"
python3 draft16_grids.py --mech "$mech" --output "$out/grid-controls.json" \
  --earlier "$earlier/target/release/examples/polybench_qualification" \
  --checked "$checked/target/release/examples/polybench_qualification" --nas "$nas/mg.A.x"
python3 metal_stream_check.py --mech "$mech" --output "$out/metal-streams.json"
swift "$mech/scripts/test-metal-binary64.swift" "$mech/hosts/gpu/src/array_aot/metal/binary64.metal"
```

To check the archived results without building the compilers, run
`python3 draft16_report.py results/apple-m1-full-draft16` and
`python3 -m unittest test_draft16`.
