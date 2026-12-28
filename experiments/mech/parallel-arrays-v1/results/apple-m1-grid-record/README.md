# MultiGrid with a structural coefficient record on the Apple M1

Mech leads on ten of the thirteen single-worker inputs. NAS Fortran
leads on all three MultiGrid classes. Mech matched the original Mech
residual bit for bit on each class. The new driver checks whether a
source file needs a linked type environment before compiling it.

[All ratios](ratios.csv) · [Object hashes](objects.json) · [MultiGrid runs](multigrid.json) · [Paired controls](grid-controls.json) · [Previous comparison](../apple-m1-grid-bands/README.md)

## One CPU worker

Each ratio divides the control time by Mech time. A ratio above one
favors Mech. MultiGrid uses fresh measurements on [this compiler](https://github.com/mech-lang/mech/commit/a30c73c8e080a6d0af7187f3f65c5fbd900233c3).
The other ten rows retain the [earlier timings](../apple-m1-full-draft16/README.md).
Recompiling reproduced every timed object. One dynamic MultiGrid binary
serves A, B and C.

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
| MultiGrid | A | NAS Fortran | 1.000× | 0.722× |
| MultiGrid | B | NAS Fortran | 1.000× | 0.746× |
| MultiGrid | C | NAS Fortran | 1.000× | 0.850× |

## Which types are checked

The [current program](../../multigrid-typed.mec) uses a structural
alias for four named FP64 coefficients.

```mech
<weights> := <{center<f64>, face<f64>, edge<f64>, corner<f64>}>
```

The [earlier source](../apple-m1-grid-phases/multigrid-typed.mec)
used `::=`. That declares a distinct type requiring an explicit
constructor. The earlier qualification driver passed this declaration
to the plain frontend, which treated it as structural. Those runs
therefore measured structural field access. They provide no evidence
for nominal type checking. The updated driver uses Mech's linked type
checker for declarations that require it. [Driver tests](https://github.com/mech-lang/mech/blob/a30c73c8e080a6d0af7187f3f65c5fbd900233c3/hosts/gpu/examples/polybench_qualification.rs)
exercise explicit construction requirements and reject inconsistent
symbolic lengths.

Two negative controls on the actual program failed before code
generation. Changing the face coefficient in the restriction pass
to `true` produced a field type error. Renaming it to `wrong` produced
an argument type error. The structural alias works with the solver's
state machine. This native path checks that each grid is a row of FP64 values. It still
checks the side length, cube volume, bounds and buffer ownership at
runtime. It does not derive a static proof of the cube volume.

## How the optimizer preserves arithmetic

The compiler reuses ordered sums across neighboring planes and
preserves every FP64 rounding point. It proves which finite checks
can be observed at the output of each path. For example, a product
can overflow to infinity and then a reciprocal can return finite
zero. Such a product requires a separate check or the original
checked computation. Before overwriting any input, the compiler
checks ownership and conservative bounds for all stages that might
fail. See the [propagation proof](https://github.com/mech-lang/mech/blob/a30c73c8e080a6d0af7187f3f65c5fbd900233c3/hosts/gpu/src/native_artifact/program/prepare/numeric_map_checks.rs)
and [in-place bounds](https://github.com/mech-lang/mech/blob/a30c73c8e080a6d0af7187f3f65c5fbd900233c3/hosts/gpu/src/native_artifact/program/compact/range_bounds.rs).

## What accounts for the speedup

We ran four CPU configurations on A and B in forward and reverse
order using identical NAS inputs. Each factor divides the sum of two
runs of the preceding configuration by the sum of two runs of the
next one. The combined column compares the first and last.

1. The [compact source](../../multigrid-compact.mec) on the [earlier compiler](../apple-m1-grid-transfers/README.md).
2. That same source on the current compiler.
3. The named record with the original solver states, produced by [the control generator](../../draft16_report.py).
4. The structural record and the final addition inside the correction pass. This retains the original grouping `u + (z + smooth(r - A z))`.

| Class | Compiler alone | Record | Moving the addition | Combined |
|---|---:|---:|---:|---:|
| A | 2.036× | 1.024× | 1.049× | 2.187× |
| B | 2.240× | 1.029× | 1.078× | 2.485× |

The combined speedups ranged from 2.16× to 2.21× on A and from
2.48× to 2.49× on B across the two orders. The addition saved a
separate pass in both orders. The record by itself gained 2–3% in
this comparison and lost 1–2% in [the preceding one](../apple-m1-grid-bands/README.md).
The measurements do not establish a repeatable speedup from the
record alone. Its benefit is making the fields and their types explicit.

## Memory and timing variation

| Class | Grid | Cycles | Peak live Mech arrays | Separate input |
|---|---:|---:|---:|---:|
| A | 256³ | 4 | 400 MiB | 128 MiB |
| B | 256³ | 20 | 400 MiB | 128 MiB |
| C | 512³ | 20 | 3.125 GiB | 1 GiB |

Peak array sizes exclude native stack storage. The generated loops
that share values between planes reserve 64 KiB of scratch space each.
The following comparison holds the denominator fixed at the current
Mech sample. It separates changes in Mech's time from variation in NAS.

| Class | Previous Mech | Earlier NAS | Fresh NAS |
|---|---:|---:|---:|
| A | 0.991× | 0.720× | 0.722× |
| B | 1.011× | 0.752× | 0.746× |
| C | 1.274× | 0.765× | 0.850× |

The full comparison used one sample per implementation and class.
Class C had no paired repeat. The machine compressed 48.73 GiB and
swapped out 0.74 GiB across the C run, compared with 63.37 GiB
and 0.78 GiB previously. These system-wide counters include other
processes and both implementations. Neither A nor B had any page
compression or swap-out. NAS took 11.2% longer on C this time, lifting
the ratio from 0.765× with the previous NAS sample to 0.850× with
the fresh one. Changes in memory pressure limit what we can infer
about the compiler from that class.

## Verification

All three NAS executables verified their results. The source input
hashes and native executable hashes matched the archived comparison.
Mech's FP64 residuals matched earlier checked Mech results bit for bit
on A, B and C. Agreement with NAS uses relative tolerance 1e-8.

On 48 asymmetric and mixed-magnitude cases and the NAS A input,
the four CPU configurations and the hybrid CPU and Metal path agreed
bit for bit. Original and decoded artifacts emitted the same object for
each configuration. The Metal checks verify execution and results.
The performance table measures one CPU worker.

## Reproduction

Set up the two drivers and NAS as described in the [full comparison](../apple-m1-full-draft16/README.md#reproduction).
Use a clean checkout of [the measured compiler](https://github.com/mech-lang/mech/commit/a30c73c8e080a6d0af7187f3f65c5fbd900233c3)
as `mech`. Set `previous` to [the previous checkout](https://github.com/mech-lang/mech/commit/639ade22b46ac56ae4da0a5bbb9e2fa1af692250).
Its previous-source object matches the [timed object](../apple-m1-grid-transfers/objects.json).
Set `nas` to the directory containing the three instrumented NAS executables.
Run from the experiment directory.

```bash
out=$(mktemp -d)
python3 draft16_suite.py multigrid --source multigrid-typed \
  --mech "$mech" --native "$nas" --work "$out"
python3 grid_transfer_check.py --typed --mech "$mech" \
  --previous "$previous/target/release/examples/polybench_qualification" \
  --nas "$nas/mg.A.x" --work "$out"
python3 grid_transfer_report.py "$out"
python3 draft16_report.py "$out" --earlier results/apple-m1-full-draft16 --recompile "$mech"
python3 -m unittest -q test_grid_transfers test_draft16
```
