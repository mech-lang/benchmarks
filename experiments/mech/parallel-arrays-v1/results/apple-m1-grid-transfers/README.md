# MultiGrid on the 8 GiB Apple M1

The new Mech compiler ran the [same FP64 program](../../multigrid-compact.mec)
**2.26× faster on Class A** and **2.32× faster on Class B** than the
previous compiler. Both launch orders favored the new build. NAS Fortran
still finished about three times sooner. Mech leads on the other ten
single-worker inputs.

[Full ratios](ratios.csv) · [Machine code checks](objects.json) · [MultiGrid samples](multigrid.json) · [CPU and Metal controls](grid-controls.json) · [Earlier language comparisons](../apple-m1-full/README.md)

## One CPU worker

Mech is 1.000×. Each control number is its mean time divided by Mech's
mean time. A number below 1 means the control finished sooner.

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
| MultiGrid | A | NAS Fortran | 1.000× | 0.327× |
| MultiGrid | B | NAS Fortran | 1.000× | 0.304× |
| MultiGrid | C | NAS Fortran | 1.000× | 0.313× |

The three MultiGrid rows are new. The [other ten measurements](../apple-m1-full-draft16/README.md)
retain their original timing revisions. Recompiling every input on
[the final revision](https://github.com/mech-lang/mech/commit/639ade22b46ac56ae4da0a5bbb9e2fa1af692250)
reproduced every recorded object hash. The dynamic MultiGrid object
also matched when compiled from a 4³ input with one iteration.

## Separating improvements in Mech from changes in NAS

Each column uses the new Mech build as 1×. The first column compares
the archived and fresh full runs. The second compares two new runs per
compiler, starting each compiler first once. The NAS columns use the
earlier and fresh NAS samples with the same fresh Mech denominator.

| Class | Previous Mech | Previous Mech in both orders | Prior NAS | Fresh NAS |
|---|---:|---:|---:|---:|
| A | 2.281× | 2.264× | 0.333× | 0.327× |
| B | 2.334× | 2.325× | 0.301× | 0.304× |
| C | 2.848× | — | 0.390× | 0.313× |

The first two columns isolate the change in Mech from any shift in NAS.
Class C had one full run per side and no paired repeat. Its Mech speedup
includes changes in memory pressure. The machine recorded 4.13 GiB of
swap-outs during the earlier Class C run and none during the new one.
It still compressed and decompressed memory. These counters cover the
whole machine, including input generation, compilation and both programs.
The sample counts are too small for a confidence interval.

| Class | Grid | Cycles | Previous peak | New peak | Input |
|---|---:|---:|---:|---:|---:|
| A | 256³ | 4 | 408 MiB | 400 MiB | 128 MiB |
| B | 256³ | 20 | 408 MiB | 400 MiB | 128 MiB |
| C | 512³ | 20 | 3.188 GiB | 3.125 GiB | 1 GiB |

The peaks count live Mech array payloads, rounded to the displayed
precision. Input storage is separate. Class C saves another 64 MiB on
top of the [earlier memory changes](../apple-m1-full-draft16/README.md#what-changed-in-multigrid).

## What the compiler proved

* The compiler traces the bits of an unsigned range index through
  division, remainder, products and sums. For a complete period, a
  predicate that fixes some of those bits gives the exact number and
  order of selected positions. To expand a row, the compiler also
  proves that each selected read uses its ordinal in that order.
* When a grid has only a filtered consumer, the CPU can calculate its
  selected cells directly. Before skipping any work, Mech checks a
  bound on every input that ensures all intermediate FP64 values would
  be finite. If that fails, it evaluates the complete grid. An overflow
  in an unselected cell must still be reported.
* Adjacent pairs inside a row use contiguous vector loads. Pairs that
  cross the periodic seam use wrapped indices. Each sum retains its
  original operands and rounding. The compiler keeps arithmetic near
  the loads to reduce register spills.

These checks use typed operations, shapes and ownership. Program names,
NAS classes, weights and input contents do not select a rule. The
[compiler tests](https://github.com/mech-lang/mech/blob/639ade22b46ac56ae4da0a5bbb9e2fa1af692250/scripts/test-compact-grid.py)
also cover different expressions, a nonzero fill, non-power-of-two
inputs, mismatched indices and failed reads.

## Correctness and measurement

The NAS initializer exported the exact right-hand side for each class.
Each Fortran executable and input matched its recorded SHA-256. The NAS
reference passed its own verification. Every Mech residual matched the
previous Mech result bit for bit and the NAS reference within a relative
tolerance of 1e-8. Only execution was timed. The full runs used NAS first
to generate each input, then one Mech call, without an added warmup.

The [additional checks](grid-controls.json) compare CPU and hybrid Metal
with the previous compiler and the archived checked evaluation. All 48
asymmetric and mixed-magnitude cases and Class A gave identical Mech
residuals. The original and decoded artifacts emitted identical objects
within each target. The hybrid keeps control flow and transfers on the
CPU and dispatches verified grid work to Metal. This checks GPU execution
and numerical agreement. The [Attention comparison](../apple-m1-attention-draft16/README.md)
contains the separate three-target performance measurements.

## Reproduction

Use the [driver build and NAS setup](../apple-m1-full-draft16/README.md#reproduction)
with two clean checkouts. Set `mech` to the
[timed revision](https://github.com/mech-lang/mech/commit/39388d96208f20881e82e558bb3af8cbe2acad8d)
and `previous` to the [previous compiler](https://github.com/mech-lang/mech/commit/c989bd4b1f7d486a4e3177a4385f6c3625fc022a).
Set `nas` to the directory containing the three instrumented executables.
Run from the experiment directory.

```bash
out=$(mktemp -d)
python3 grid_transfer_check.py --mech "$mech" \
  --previous "$previous/target/release/examples/polybench_qualification" \
  --nas "$nas/mg.A.x" --work "$out"
python3 draft16_suite.py multigrid --source multigrid-compact \
  --mech "$mech" --native "$nas" --work "$out"
python3 grid_transfer_report.py "$out"
python3 draft16_report.py "$out" --earlier results/apple-m1-full-draft16 --recompile "$mech"
```

To check the final revision, rebuild both drivers there and repeat only
the last command with that checkout. Keep the earlier timing revisions
in the CSV. The regression tests also verify the stored samples without
requiring an M1.

```bash
python3 -m unittest -q test_grid_transfers test_draft16
```
