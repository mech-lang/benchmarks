# MultiGrid with typed coefficients on the Apple M1

The [new Mech program](../apple-m1-grid-phases/multigrid-typed.mec) uses a named record
for four FP64 weights. With the new compiler it ran **2.14× faster on
Class A** and **2.25× faster on B** in paired runs. NAS Fortran still
finished sooner on A, B and C. Mech led on the ten other CPU inputs.

[Full ratios](ratios.csv) · [Object hashes](objects.json) · [Measurements](multigrid.json) · [Control runs](grid-controls.json) · [Previous comparison](../apple-m1-grid-transfers/README.md)

## One CPU worker

Each ratio divides the control's time by Mech's time. Values above 1
favor Mech. The three MultiGrid rows are new measurements on the 8 GiB
M1. The other ten keep their [earlier samples](../apple-m1-full-draft16/README.md)
and compiler revisions. Recompiling all thirteen cases reproduced their
recorded object hashes. For MultiGrid the same object serves every size.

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
| MultiGrid | A | NAS Fortran | 1.000× | 0.697× |
| MultiGrid | B | NAS Fortran | 1.000× | 0.686× |
| MultiGrid | C | NAS Fortran | 1.000× | 0.419× |

## How much came from the compiler

We ran the [previous source](../../multigrid-compact.mec) on both
compilers, then the typed source on the new compiler. We also ran the
three in reverse order. Each ratio uses the sum of the two samples per
configuration. In both orders the compiler change and the source change
each improved A and B. The size of the source improvement varied more
on B, from 1.10× to 1.26×.

| Class | Compiler alone | Source on new compiler | Combined |
|---|---:|---:|---:|
| A | 1.967× | 1.088× | 2.141× |
| B | 1.904× | 1.182× | 2.252× |

The source measurement includes both the record and a change in when
the program adds the correction. The solver now evaluates
`u + (z + smooth(r - A z))` before passing the updated approximation
into the next state. This leaves the final addition in the same block
as the smoothing operation so the compiler can write the combined
result directly. The grouping of every FP64 sum and product is unchanged.

## Controlling for NAS and memory pressure

The first column compares the two archived Mech samples. The second uses
the paired runs above. The final two columns divide the previous and
fresh NAS samples by the same new Mech time.

| Class | Previous Mech | Previous Mech in both orders | Prior NAS | Fresh NAS |
|---|---:|---:|---:|---:|
| A | 2.124× | 2.141× | 0.695× | 0.697× |
| B | 2.289× | 2.252× | 0.696× | 0.686× |
| C | 1.123× | — | 0.352× | 0.419× |

Each full run includes one execution per program per class, with NAS
first to generate the input. Class C has no paired repeat. During the
C run the machine compressed 147.2 GiB of pages and swapped out 0.97 GiB.
The counters cover the whole machine during input generation, compilation
and both executions. A page can be counted repeatedly. Class C is
especially sensitive to memory pressure and to the choice of NAS sample.
These exploratory timings are too few to support confidence intervals.

| Class | Grid | Cycles | Peak live Mech arrays | Separate input |
|---|---:|---:|---:|---:|
| A | 256³ | 4 | 400 MiB | 128 MiB |
| B | 256³ | 20 | 400 MiB | 128 MiB |
| C | 512³ | 20 | 3.125 GiB | 1 GiB |

## What the type information establishes

* The four named fields are FP64 scalars. The compiler follows their
  checked offsets through construction and projection when the record
  carries no owners, conversions or tag tests. A different field order
  is legal. Neither field names nor values select the optimization.
* Input lengths still vary. The generated code checks the side, cube
  size and coordinate masks. The compiler proves which reads come
  from the compact input and which give positive zero. An expansion
  can feed its sole grid consumer directly, with no full array of
  zeros between them.
* Adjacent output pairs share reads and exactly matching intermediate
  results. A filtered map computes two selected cells together after
  checking a bound for every input, including omitted cells. Zero
  folding respects negative zero. If the proof or a guard fails, the
  original checked path remains available.

All three Mech residuals matched the previous Mech results bit for bit.
NAS passed its verification and agreed within a relative tolerance of
1e-8. The input and executable hashes match the archived NAS runs.
The 48 asymmetric and mixed-magnitude cases plus NAS A matched the
archived checked Mech result on CPU and hybrid Metal. The latter ran
the grid operations on the GPU with CPU control flow. Original and
decoded Mech artifacts emitted identical objects for each target.

## Reproduction

This historical run used a driver that treated the nominal declaration
as a structural record. The [archived source](../apple-m1-grid-phases/multigrid-typed.mec)
preserves those exact bytes. For the commands below use the
[historical experiment checkout](https://github.com/mech-lang/benchmarks/tree/470323996fb0078cecdb7ac4762e1d6e0b75181e/experiments/mech/parallel-arrays-v1).
The [current source](../../multigrid-typed.mec) declares the structural alias explicitly.

Set up the two drivers and NAS as described in the [full comparison](../apple-m1-full-draft16/README.md#reproduction).
Use a clean checkout of [the measured compiler](https://github.com/mech-lang/mech/commit/521d4c111f2d90bd5816344b0cf647578dfaf5fe)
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
