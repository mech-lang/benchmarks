# MultiGrid with periodic rows and fused updates

These measurements compare two Mech compilers on the [same program](../../multigrid-stencil.mec),
[host](../../m1/baselines/grid_worker.rs) and NAS input bytes. Each time is
the mean of two calls with one CPU worker on an Apple M1 on AC power.
The speedup column uses the [previous compiler](../apple-m1-multigrid/README.md).
The final column divides current Mech time by **fresh NAS Fortran time**.

| Class | Grid | Cycles | Previous Mech (s) | Current Mech (s) | Mech speedup | NAS (s) | NAS speed vs. Mech |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 256³ | 4 | 0.716 | 0.499 | 1.44× | 0.383 | 1.30× |
| B | 256³ | 20 | 3.359 | 2.308 | 1.46× | 1.665 | 1.39× |
| C | 512³ | 20 | 41.673 | 30.132 | 1.38× | 16.676 | 1.81× |

[Raw calls, residuals and hashes](grid-mech.json) · [Compiler metadata](codegen.json) · [Timing protocol](../apple-m1-baselines/README.md#multigrid)

The 512³ case is sensitive to memory pressure on this 8 GiB machine.
The two Mech calls took 30.870 and 29.394 seconds and NAS took
18.542 and 14.810 seconds. Two samples cannot establish a stable
ratio. The previous Mech times were collected in a separate session.

## What took time

A stencil reads neighbors of each output position. In this program the
residual and smoothing loops make 22 reads per cell. To see where the
time went, we sampled a Class B call of each compiler's standalone worker
at 1 ms intervals with macOS `sample`. These runs were separate from the
timed comparison. The columns count samples with the given function at
the top of the stack.

| Worker | Samples | Residual and smoothing loops | Outer entry |
|---|---:|---:|---:|
| Previous | 2,174 | 1,516 (69.7%) | 254 (11.7%) |
| Current | 1,433 | 1,024 (71.5%) | 13 (0.9%) |

The loop column groups the five variable-size maps at headers 786,
977, 1329, 1520 and 1701. Their local symbols, in object order, are
`.Lfn11`, `.Lfn12`, `.Lfn16`, `.Lfn17` and `.Lfn18`. The outer entry
includes array operations and control flow. These are sampled shares,
so a higher share can occur while total time falls.

In a separate one-worker run with NAS timers enabled, Class B took
1.798 s. NAS reported 0.842 s in residuals, 0.463 s in smoothing,
0.240 s in restriction and 0.142 s in interpolation. The Fortran
`resid` and `psinv` loops use halo cells and reuse sums of four neighbors
in adjacent outputs. Mech groups those additions differently. Regrouping
them could change rounding, so this compiler preserves the source order.

## What changed

Class A trials helped us choose the loop structure before the release run.
Three calls with periodic row addressing took 0.569, 0.562 and 0.565 s.
Adding the fused updates brought those calls down to 0.500, 0.498 and
0.493 s. Computing two rows at once slowed them to 0.645, 0.631 and
0.626 s, so we dropped that version. These were development builds
before the memory changes. The comparison above uses the release build.

* The compiler follows the index arithmetic and branches over every
  boundary and interior region of a square or cube. When it proves the
  same offsets and floating-point operations everywhere, it computes row
  addresses once and carries adjacent pairs across SIMD iterations. The
  coarsest grid still uses the ordinary checked loop.
* Three maps fold the next elementwise operation into the same loop.
  The finest smoothing update can reuse its other operand after the
  last read. It checks exclusive ownership, capacity, shape and disjoint
  inputs before writing. It recomputes exceptional pairs in scalar order
  before storing them.
* Peak live numeric payload fell from 384 to 320 MiB on A and B, and
  from 3 to 2.5 GiB on C, plus 24 bytes in each case. This excludes the
  immutable host input and idle storage. The macOS allocator prefers
  whole matching mappings and packs smaller requests into larger mappings.

All six NAS verification checks passed. All three Mech RMS residuals
matched the previous compiler exactly and agreed with NAS to a relative
tolerance of 10⁻⁸. All six original and decoded artifacts emitted the
same object bytes and schedule, with 101,668 bytes of generated code.
We also repeated the [16 asymmetric controls](../apple-m1-multigrid/README.md)
against the previous executable. Every returned residual matched bit for bit. This
compares final RMS residuals. The compiler tests separately check every
output cell of independent 2D and 3D formulas against scalar execution.

## Reproduction

Use the [pinned toolchain and CFAL source](../apple-m1-baselines/README.md#reproduction)
and Mech revision `bb3d2a339e566136182dcd67b62914edf24c3848`.
The previous compiler was `bcbeb77e717c4b565d919ab0107fad2176758790`.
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
python3 multigrid_report.py "$work" --baseline results/apple-m1-multigrid
```

Use `python3 multigrid_report.py results/apple-m1-periodic --baseline results/apple-m1-multigrid`
to verify the archived comparison without rebuilding.
