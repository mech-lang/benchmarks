# Reusing checked FP64 bounds on the Apple M1

With the [same Mech source](../../multigrid-typed.mec) and input, the
[compiler change](https://github.com/mech-lang/mech/commit/8103984e949a1abbb81c5b150a8c2e1bdcc4b24b)
made MultiGrid **1.028× faster on A** and **1.053× faster on B** in
paired runs. NAS Fortran still leads on all three classes.

[All ratios](ratios.csv) · [Object hashes](objects.json) · [MultiGrid runs](multigrid.json) · [Paired controls](grid-controls.json) · [Previous comparison](../apple-m1-grid-record/README.md)

## One CPU worker

Each ratio divides control time by Mech time. Values above one favor
Mech. MultiGrid ran again on all three classes with one dynamic
binary. The other ten inputs retain their [previous timings](../apple-m1-full-draft16/README.md).
The first comparison used the new compact driver for MultiGrid and
Quickhull and the existing array driver for N-body and Attention.
After the [ordered reduction checks](https://github.com/mech-lang/mech/commit/8402b6838de54c1e39dd935d0fa57d4c33c4206c)
we rebuilt both drivers. The [independent recompilation](objects-8402b6838d.json)
reproduced the timed machine code for all thirteen inputs. The timings
and compiler revisions in the table refer to the measured runs.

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
| MultiGrid | A | NAS Fortran | 1.000× | 0.782× |
| MultiGrid | B | NAS Fortran | 1.000× | 0.798× |
| MultiGrid | C | NAS Fortran | 1.000× | 0.852× |

## Compiler comparison

In the full run each program ran once per class. The paired column
divides the sum of two previous Mech samples by the sum of two current
ones, running each version first once. The last two columns use the
same current Mech measurement with two different NAS measurements.

| Class | Previous Mech | Previous Mech in both orders | Prior NAS | Fresh NAS |
|---|---:|---:|---:|---:|
| A | 1.080× | 1.028× | 0.780× | 0.782× |
| B | 1.070× | 1.053× | 0.798× | 0.798× |
| C | 1.043× | — | 0.887× | 0.852× |

The paired speedups were 1.023× and 1.034× on A and 1.048× and
1.057× on B. These comparisons isolate the compiler better than the
two separate full runs. All three residuals matched the original Mech
FP64 results bit for bit. NAS verified all three results, and Mech
agreed with NAS within a relative tolerance of 1e-8.

Peak live Mech array storage stayed at 400 MiB on A and B and
3.125 GiB on C. The separate input used 128 MiB and 1 GiB respectively.
The M1 recorded no compression or swap-out during A or B. The C run
recorded 50.24 GiB of compression and 0.53 GiB of swap-out system-wide.
That class has no paired repeat. Both Mech and NAS finished sooner on C
than in the previous run, leaving the ratio almost unchanged.

## What the compiler proves

The [preflight check](https://github.com/mech-lang/mech/blob/8103984e949a1abbb81c5b150a8c2e1bdcc4b24b/hosts/gpu/src/native_artifact/program/compact/grid_fusion/reuse.rs)
bounds the absolute value of every cell by a power of two. It can
carry that bound into a later operation while the logical array value
remains unchanged. Addition or subtraction costs at most one exponent
bit beyond the larger bound. Multiplication adds the exponents. A
periodic translation only changes which cell is read.

Changing any word of the array view clears its bound. A missing bound
or one too large for the next computation triggers the original scan.
The compiler still verifies shape, exclusivity and disjoint storage
before writing in place. The arithmetic keeps its original grouping.
No program name, class, coefficient or input size selects this proof.

The two CPU versions and the hybrid Metal program returned identical
residual bits on 48 asymmetric and mixed-magnitude cases plus NAS A.
The Metal checks cover execution and numerical agreement. The table
above measures CPU performance. Original and decoded artifacts
produced identical objects within each configuration.

## Reproduction

Follow the [setup instructions](../apple-m1-full-draft16/README.md#reproduction)
for the M1 builds and instrumented NAS executables. Use
[the measured compiler](https://github.com/mech-lang/mech/commit/8103984e949a1abbb81c5b150a8c2e1bdcc4b24b)
as `mech` and [the previous compiler](https://github.com/mech-lang/mech/commit/a30c73c8e080a6d0af7187f3f65c5fbd900233c3)
as `previous`. Set `nas` to the directory containing the three NAS
executables. Run from the experiment directory.

```bash
out=$(mktemp -d)
python3 draft16_suite.py multigrid --source multigrid-typed \
  --mech "$mech" --native "$nas" --work "$out"
python3 grid_transfer_check.py --same-source --mech "$mech" \
  --previous "$previous/target/release/examples/polybench_qualification" \
  --nas "$nas/mg.A.x" --work "$out"
python3 grid_transfer_report.py "$out"
python3 draft16_report.py "$out" --earlier results/apple-m1-full-draft16 --recompile "$mech"
python3 -m unittest -q test_grid_transfers test_draft16
```

This run reused the [previous worker](../apple-m1-grid-record/grid-controls.json)
after checking its executable and source hashes. The commands above
rebuild it and check its object hash against that same archive.
