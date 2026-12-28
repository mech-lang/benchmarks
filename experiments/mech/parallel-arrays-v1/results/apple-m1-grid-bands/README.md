# Reusing exact grid sums on the 8 GiB Apple M1

The compiler ran the same typed Mech program **1.05× faster on A,
1.07× on B and 1.76× on C** than in the previous full run. NAS Fortran
still finished sooner on all three. Mech leads on the other ten CPU
inputs. All three Mech residuals match the original arithmetic bit for bit.

[Full ratios](ratios.csv) · [Machine code checks](objects.json) · [MultiGrid runs](multigrid.json) · [CPU and Metal checks](grid-controls.json) · [Earlier typed run](../apple-m1-grid-phases/README.md)

## One CPU worker

Each ratio is the control time divided by Mech's time. Numbers above
one favor Mech. The three MultiGrid rows are new. The ten [earlier CPU
measurements](../apple-m1-full-draft16/README.md) retain their timing
revisions. Recompilation on [the measured compiler](https://github.com/mech-lang/mech/commit/79b95584f35e772b969dd02035a3d9a78379b3fd)
reproduced all 13 object hashes. One dynamic MultiGrid object serves
all three classes.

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
| MultiGrid | A | NAS Fortran | 1.000× | 0.726× |
| MultiGrid | B | NAS Fortran | 1.000× | 0.743× |
| MultiGrid | C | NAS Fortran | 1.000× | 0.600× |

## What changed in the compiler

The [typed source](../apple-m1-grid-phases/multigrid-typed.mec) is unchanged from the
[previous measurement](../apple-m1-grid-phases/README.md). The compiler
now carries some intermediate values from one plane to the next.
It identifies each expression by its definition and the coordinates
of its inputs. It keeps the original order of every FP64 sum and
product. If computing a new row and retrieving the previous rows
saves enough operations, it evaluates a band of complete rows in
a separate native function. Each function reserves 64 KiB for
temporary values. The first two planes initialize the stored results.

For an immutable input used at the output position, the compiler
can compare whole blocks of input bytes once and reuse the first
block for exact duplicates. It checks all bytes, including sign bits.
Partial blocks, split rows and mismatches keep their original addresses.
The [compiler tests](https://github.com/mech-lang/mech/blob/79b95584f35e772b969dd02035a3d9a78379b3fd/scripts/test-compact-grid.py)
include an unrelated program that takes differences, an input whose
second block differs by a single negative zero, and overflows.

## Holding the source fixed

Each column divides the indicated sample by the new Mech sample.
Only the first column changes the Mech compiler with the typed program
held fixed. The two NAS columns show the effect of timing variation
in the reference. All three full inputs have one sample per program.

| Class | Earlier typed Mech | Earlier NAS | Fresh NAS |
|---|---:|---:|---:|
| A | 1.049× | 0.731× | 0.726× |
| B | 1.072× | 0.735× | 0.743× |
| C | 1.758× | 0.737× | 0.600× |

The Class C run is sensitive to memory pressure. During this run the
system compressed 63.4 GiB of pages, down from 147.2 GiB in the previous
run. Swap-outs fell from 0.97 GiB to 0.78 GiB. The counters include input
generation, compilation, both executions and other activity on the
machine. A page can be counted repeatedly. The improvement on C combines
compiler changes and differences in memory pressure. There was no paired
Class C repeat, and these samples are too few for a confidence interval.

| Class | Grid | Cycles | Peak live Mech arrays | Separate input |
|---|---:|---:|---:|---:|
| A | 256³ | 4 | 400 MiB | 128 MiB |
| B | 256³ | 20 | 400 MiB | 128 MiB |
| C | 512³ | 20 | 3.125 GiB | 1 GiB |

These array peaks were unchanged from the previous typed run. They
exclude the call stack. The [schedule metadata](grid-controls.json)
reports the stack size for each generated row loop.

## Separating the type change from the state transition

We timed four CPU configurations on the same A and B inputs in both
orders. The first uses the [previous compact program](../../multigrid-compact.mec)
and its [archived compiler](../apple-m1-grid-transfers/README.md).
The next uses that source on the new compiler. The third changes the
coefficients to named FP64 record fields and keeps the old solver states.
The last also evaluates the final addition before changing states. This
lets the compiler include the addition in the loop that computes the
correction. The [record-only control](../../draft16_report.py) takes
the old state definitions and transitions verbatim.

Each factor compares two adjacent configurations, using the sum of the
two times for each. The combined factor compares the first and last.

| Class | Compiler alone | Record | Moving the addition | Combined |
|---|---:|---:|---:|---:|
| A | 2.017× | 0.990× | 1.059× | 2.114× |
| B | 2.311× | 0.986× | 1.072× | 2.442× |

The record gives each coefficient a name and a checked FP64 type. Its
two measurements were slightly slower in both orders. Moving the addition
improved both classes in both orders. With the compiler held fixed the two
changes together gave 1.048× on A and 1.057× on B. These short comparisons
show where to investigate further. Differences of a few percent need more
samples to establish their size.

| Class | First configuration | Compiler alone | Record | Moving the addition | Combined |
|---|---|---:|---:|---:|---:|
| A | Previous | 2.107× | 0.987× | 1.063× | 2.210× |
| A | Current | 1.926× | 0.993× | 1.056× | 2.018× |
| B | Previous | 2.299× | 0.983× | 1.083× | 2.448× |
| B | Current | 2.323× | 0.989× | 1.060× | 2.435× |

## Numerical checks

The NAS initializer exported the exact input for each class. Its
executables and inputs matched the recorded hashes and NAS passed its
verification. Mech's FP64 residual matched the original Mech program
bit for bit on A, B and C. Agreement with Fortran uses a relative
tolerance of 1e-8. On 48 asymmetric and mixed-scale cases and NAS A,
all four CPU configurations and the hybrid Metal path produced the
same residual bits as the archived checked evaluation. Original and
decoded artifacts emitted identical objects for each configuration.
The hybrid results check execution and numerical agreement on the GPU.

## Reproduction

This historical run used a driver that treated the nominal declaration
as a structural record. The [archived source](../apple-m1-grid-phases/multigrid-typed.mec)
preserves those exact bytes. For the commands below use the
[historical experiment checkout](https://github.com/mech-lang/benchmarks/tree/470323996fb0078cecdb7ac4762e1d6e0b75181e/experiments/mech/parallel-arrays-v1).
The [current source](../../multigrid-typed.mec) declares the structural alias explicitly.

Set up the two drivers and NAS as described in the [full comparison](../apple-m1-full-draft16/README.md#reproduction).
Use a clean checkout of [the measured compiler](https://github.com/mech-lang/mech/commit/79b95584f35e772b969dd02035a3d9a78379b3fd)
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
