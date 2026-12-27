# MultiGrid after vectorizing checked range maps

We reran all three NAS classes on an Apple M1 with one CPU worker per
program on AC power. The [Mech source](../../multigrid-stencil.mec),
[timing host](../../m1/baselines/grid_worker.rs) and input bytes match the
[previous run](../apple-m1-baselines/grid-mech.json). Each time is the mean
of two calls. The speedup divides the previous Mech time by the current
one. The last column divides current Mech time by **fresh NAS time**.
Mech is 1.00× in that comparison.

| Class | Grid | Cycles | Previous Mech (s) | Current Mech (s) | Mech speedup | NAS (s) | NAS speed vs. Mech |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 256³ | 4 | 5.089 | 0.716 | 7.11× | 0.379 | 1.89× |
| B | 256³ | 20 | 25.273 | 3.359 | 7.52× | 1.659 | 2.02× |
| C | 512³ | 20 | 297.432 | 41.673 | 7.14× | 15.921 | 2.62× |

[Raw calls, residuals and hashes](grid-mech.json) · [Compiler metadata](codegen.json) · [Original timing protocol](../apple-m1-baselines/README.md#multigrid)

Both NAS runs for each class passed verification. Mech returned exactly
the same FP64 RMS residual as the previous compiler for every class. The
comparison with NAS uses a relative tolerance of 10⁻⁸. This checks the
final residual. The solver returns a scalar and does not expose all
intermediate grids.

We also compared the old and new Class A executables on 16 asymmetric
controls. The FP64 residuals matched bit for bit for every combination of
side 4, 8, 16 or 32 and cycle count 1, 2, 4 or 7. With zero-based coordinates
and x varying fastest, each input cell was
`((23*x + 31*y + 11*z + 7*x*z - 3*y*z + 29*x*y) % 79 - 39) / 32`.

Class C is sensitive to memory pressure on this 8 GiB machine. The
two Mech calls took 42.190 and 41.156 seconds. NAS took 17.898
and 13.944 seconds. Two samples give a useful comparison on this
machine but do not establish a stable ratio across runs.

## Why the previous compiler was slow

Six stencil loops read 22 values apiece and had 131 or 142 steps, above
the 64-step limit for ordinary scalar maps. The previous paired stencil
optimization assumes a fixed one-dimensional traversal. These loops wrap
in three dimensions, and their dimensions come from the input.

Raising the global limit to 192 in an isolated Class A trial took 7.408
and 7.365 seconds, both slower than the 5.267-second control. The result
was still correct. The scalar map repeated the index and control work at
every cell. We restored the limit.

The new compact compiler checks a stretch of cells that follow the same
branches and have constant index strides. It computes the wrap and bounds
checks at the start of the stretch, evaluates two FP64 cells at a time and
reuses adjacent windows when their addresses agree. It handles short tails
with scalar instructions. The same generated object serves all three NAS
classes. Decoding the artifacts preserved the object bytes and the
schedule in every case. The metadata lists six stencil maps,
twelve grid transfers and two contiguous reads. These counts describe
emitted code. Runtime guards decide when an individual run can use SIMD.

On macOS the compact runtime reuses disjoint parts of retired arrays
within a call. Class C still needs 3 GiB of live numeric storage plus
a 1 GiB host input. This logical peak excludes the allocator's unused
memory and differs from the process footprint. The results cover the
standalone CPU entry with the NAS right-hand side. The Futhark study
uses different input data.

## Reproduction

Use the [original toolchain and CFAL release](../apple-m1-baselines/README.md#reproduction)
and Mech revision `bcbeb77e717c4b565d919ab0107fad2176758790`. The
previous compiler was `59b24d1d0f031ea77d1719135ec37e90e4adf275`.
Run from the experiment directory with `mech` and `cfal` set to the
two checkout paths.

```sh
(
  cd "$mech" &&
  cargo build --locked --release -p mech-gpu --no-default-features \
    --features canonical-native-program --example polybench_qualification
)
work=$(mktemp -d)
for kernel in multigrid grid-mech
do
  python3 baseline_cpu.py --cfal "$cfal" --mech "$mech" --work "$work" --kernel "$kernel" --samples 2
done
python3 multigrid_report.py "$work"
```

Run `python3 multigrid_report.py` without arguments to verify the archived
inputs, builds and residuals against the previous run and print this table.
