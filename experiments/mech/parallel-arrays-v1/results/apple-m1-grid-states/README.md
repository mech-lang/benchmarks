# Array bounds across state transitions on Apple M1

Keeping checked bounds with typed arrays made the [same Mech program](../../multigrid-typed.mec)
**1.087× faster on A** and **1.091× faster on B** in paired runs.
NAS Fortran still leads on all three MultiGrid inputs. Each residual
matches the original Mech result bit for bit.

[All ratios](ratios.csv) · [Machine code hashes](objects.json) · [MultiGrid runs](multigrid.json) · [Paired controls](grid-controls.json) · [Previous comparison](../apple-m1-grid-bounds/README.md)

## One CPU worker

The last column divides the control time by the Mech time. Values
above one favor Mech. One new binary ran all three MultiGrid classes.
The other ten inputs retain their [earlier measurements](../apple-m1-full-draft16/README.md).
Recompiling every input with the [current compiler](https://github.com/mech-lang/mech/commit/2cd9906680bf7fcaff958822f02e6eb35fdc0f34)
reproduced the exact timed machine code.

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
| MultiGrid | A | NAS Fortran | 1.000× | 0.844× |
| MultiGrid | B | NAS Fortran | 1.000× | 0.873× |
| MultiGrid | C | NAS Fortran | 1.000× | 0.578× |

## Isolating the compiler change

The full comparison measured each program once per class. For A and B
we also ran the old and new Mech workers in both orders. The paired
column divides the total time for the two old runs by the total for
the two new runs. The individual ratios were 1.084× and 1.091× on A
and 1.087× and 1.095× on B.
The two NAS columns use the same new Mech time so that changes in
the reference time are visible.

| Class | Previous Mech | Previous Mech in both orders | Prior NAS | Fresh NAS |
|---|---:|---:|---:|---:|
| A | 1.055× | 1.087× | 0.825× | 0.844× |
| B | 1.086× | 1.091× | 0.866× | 0.873× |
| C | 0.701× | — | 0.597× | 0.578× |

Each NAS run verified successfully. Mech agreed with the corresponding
NAS result to within a relative tolerance of 1e-8. The previous and
current CPU workers and the current hybrid Metal worker also matched
the archived Mech residual bits on 48 asymmetric and mixed-magnitude
inputs and on NAS A. The Metal checks establish execution and accuracy.
The performance table covers one CPU worker.

## Memory

Peak live Mech arrays remained at 400 MiB on A and B and 3.125 GiB
on C. The separate input occupied 128 MiB on A and B and 1 GiB on C.
The table reports changes in system-wide virtual memory counters in GiB
during each class, covering both programs and compilation. A page can
be compressed more than once. Class C experienced substantial memory
pressure. The repeat below separates the observation windows.

| Class | Compressed | Decompressed | Swapped out | Swapped in |
|---|---:|---:|---:|---:|
| A | 0.000 | 0.214 | 0.000 | 0.003 |
| B | 0.000 | 0.209 | 0.000 | 0.000 |
| C | 67.761 | 65.233 | 1.746 | 1.198 |

## Repeating the three programs in reverse order

During the first C run the system compressed over 67 GiB. We kept it in the
table above, then reran all three classes without compiling between
workers. We ran NAS, previous Mech and current Mech, then reversed
the order. The two Mech processes each streamed the input from disk.
[Each observation](order-repeat.json) records its own system-wide
memory counters, executable hash, input hash and residual bits.

The first two columns in each group divide that worker's time by
current Mech time in the same order. The combined columns divide the
two totals. Values above one favor current Mech.

| Class | NAS first | NAS last | NAS combined | Previous before current | Previous after current | Previous combined |
|---|---:|---:|---:|---:|---:|---:|
| A | 0.855× | 0.845× | 0.850× | 1.082× | 1.093× | 1.088× |
| B | 0.876× | 0.868× | 0.872× | 1.124× | 1.117× | 1.121× |
| C | 0.650× | 0.493× | 0.566× | 1.613× | 0.975× | 1.270× |

A and B improved in both orders. C ranged from 1.613× to 0.975×
against the previous Mech build, reversing the winner. The combined
1.270× for C is too sensitive to memory pressure to attribute to the
compiler. These are the system-wide counter changes in GiB while
each C process ran, in launch order.

| Worker | Compressed | Decompressed | Swapped out | Swapped in |
|---|---:|---:|---:|---:|
| NAS | 25.621 | 24.381 | 0.000 | 0.012 |
| Previous Mech | 71.561 | 69.604 | 1.609 | 1.104 |
| Current Mech | 35.683 | 31.723 | 0.168 | 0.122 |
| Current Mech | 43.326 | 41.760 | 0.661 | 0.569 |
| Previous Mech | 39.788 | 38.143 | 0.425 | 0.295 |
| NAS | 9.842 | 9.948 | 0.000 | 0.074 |

## Why the compiler can reuse a bound

The [typed layout](https://github.com/mech-lang/mech/blob/2cd9906680bf7fcaff958822f02e6eb35fdc0f34/hosts/gpu/src/native_artifact/program/compact/layout.rs)
identifies FP64 views inside records, tuples and tagged state payloads.
The [copy check](https://github.com/mech-lang/mech/blob/2cd9906680bf7fcaff958822f02e6eb35fdc0f34/hosts/gpu/src/native_artifact/program/compact/view_bounds.rs)
requires all six words of a view to come from the same source in order.
It snapshots the source bound before any overlapping writes. Only after
the original guards and copies succeed can the destination inherit it.
A partial write still clears the bound.

During a private traversal the [finite check](https://github.com/mech-lang/mech/blob/2cd9906680bf7fcaff958822f02e6eb35fdc0f34/hosts/gpu/src/native_artifact/program/compact/grid_fusion/checks.rs)
keeps the largest exponent across both SIMD lanes and all required
checks. An all-ones exponent triggers the original error path. Only a
checked output can publish this measured bound. The next operation must
still prove its own intermediate results fit. It rescans if the bound
is absent or too loose. Shape and ownership checks still apply.

The same rules apply across program names, grid sizes and coefficients.
The source, order of operations and FP64 grouping are unchanged.
The [state transition test](https://github.com/mech-lang/mech/blob/2cd9906680bf7fcaff958822f02e6eb35fdc0f34/scripts/test-compact-grid.py)
moves views between tuple positions and checks both ordinary results
and overflows after two squarings.

## Reproduction

Follow the [setup instructions](../apple-m1-full-draft16/README.md#reproduction)
for the M1 drivers and instrumented NAS executables. Set `mech` to
[the measured revision](https://github.com/mech-lang/mech/commit/2cd9906680bf7fcaff958822f02e6eb35fdc0f34),
`previous` to [the earlier revision](https://github.com/mech-lang/mech/commit/8103984e949a1abbb81c5b150a8c2e1bdcc4b24b)
and `nas` to the directory containing the three NAS executables.
Run from the experiment directory.

```bash
out=$(mktemp -d)
python3 draft16_suite.py multigrid --source multigrid-typed \
  --mech "$mech" --native "$nas" --work "$out"
python3 grid_transfer_check.py --same-source --previous-archive apple-m1-grid-bounds \
  --mech "$mech" --previous "$previous/target/release/examples/polybench_qualification" \
  --nas "$nas/mg.A.x" --work "$out"
python3 grid_transfer_report.py "$out"
python3 grid_repeat.py "$out" --previous "$out/checked/worker" \
  --current "$out/current/worker" --nas "$nas"
python3 draft16_report.py "$out" --earlier results/apple-m1-full-draft16 --recompile "$mech"
python3 -m unittest -q test_grid_transfers test_draft16
```

The measured comparison reused the [archived worker](../apple-m1-grid-bounds/grid-controls.json)
after checking its executable, machine code and source hashes. The
commands above rebuild it and check the machine code against the archive.
