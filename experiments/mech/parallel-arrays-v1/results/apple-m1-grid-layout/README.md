# MultiGrid on Apple M1 with separate scratch planes

The [typed Mech program](../../multigrid-typed.mec) ran on one CPU worker
against the single-worker NAS Fortran implementation. The same Mech machine
code handled all three classes. Across the paired runs, NAS time divided
by Mech time was **1.039× on A, 1.074× on B and 1.207× on C**. Mech is 1.000×.
Higher ratios favor Mech. A ratio of 1.05× means NAS took 5% longer.

[Paired ratios](paired.csv) · [Initial suite](ratios.csv) · [MultiGrid runs](multigrid.json) · [Paired runs](order-repeat.json) · [Correctness controls](grid-controls.json) · [Machine code hashes](objects.json) · [Previous comparison](../apple-m1-grid-stream/README.md)

## Paired runs

The first pass measured **0.845× on B**, below parity. To test how repeatable
this was, we fixed the counts before collecting the paired runs. We ran
five pairs on A and B and three on the larger C. Each pair ran NAS, the
previous Mech worker and the new Mech worker, then reversed that order.
There was no compilation between launches. Both compilers received the
same source, inputs and iteration counts. Mech finished ahead of NAS in
all 26 paired comparisons. The measurements do not establish why the
initial B launch was slower.

The measurements cover one 8 GiB M1 on AC power. Each launch timed
a single invocation. The NAS initializer supplied the input before
timing. Compilation, linking and input generation are outside the
timers. The counts describe this experiment and do not establish a
confidence interval for other machines or runs.

Each column divides the named worker's total time by the new Mech worker's
total time for the corresponding launches. The last three columns compare
the earlier compiler with the current one, independent of NAS.

| Class | Runs per worker | NAS first | NAS last | NAS combined | Previous before current | Previous after current | Previous Mech combined |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 10 | 1.035× | 1.044× | 1.039× | 1.073× | 1.082× | 1.078× |
| B | 10 | 1.076× | 1.072× | 1.074× | 1.100× | 1.099× | 1.099× |
| C | 6 | 1.252× | 1.162× | 1.207× | 1.048× | 1.061× | 1.055× |

The next table counts individual paired launches at or above parity.
The median uses individual NAS / Mech ratios. Fixed NAS uses the previous
archive's NAS time divided by the new Mech mean. The final column adds
the first pass to the paired totals, giving each timed launch equal weight.

| Class | At parity or faster | Median | Fixed NAS | Initial | Including initial |
|---|---:|---:|---:|---:|---:|
| A | 10/10 | 1.041× | 1.044× | 1.016× | 1.037× |
| B | 10/10 | 1.075× | 1.070× | 0.845× | 1.048× |
| C | 6/6 | 1.185× | 1.290× | 1.252× | 1.214× |

<details>
<summary>Every forward and reverse pair</summary>

| Class | Pair | NAS first | NAS last | NAS combined | Previous before current | Previous after current | Previous Mech combined |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 1 | 1.039× | 1.042× | 1.041× | 1.080× | 1.084× | 1.082× |
| A | 2 | 1.052× | 1.053× | 1.052× | 1.080× | 1.093× | 1.087× |
| A | 3 | 1.036× | 1.053× | 1.045× | 1.068× | 1.095× | 1.082× |
| A | 4 | 1.031× | 1.043× | 1.037× | 1.082× | 1.071× | 1.077× |
| A | 5 | 1.016× | 1.028× | 1.022× | 1.055× | 1.067× | 1.061× |
| B | 1 | 1.075× | 1.076× | 1.075× | 1.105× | 1.098× | 1.102× |
| B | 2 | 1.076× | 1.056× | 1.066× | 1.101× | 1.095× | 1.098× |
| B | 3 | 1.074× | 1.072× | 1.073× | 1.105× | 1.107× | 1.106× |
| B | 4 | 1.083× | 1.082× | 1.082× | 1.097× | 1.099× | 1.098× |
| B | 5 | 1.071× | 1.075× | 1.073× | 1.089× | 1.098× | 1.093× |
| C | 1 | 1.188× | 1.118× | 1.154× | 1.062× | 1.044× | 1.053× |
| C | 2 | 1.390× | 1.211× | 1.302× | 1.026× | 1.086× | 1.055× |
| C | 3 | 1.182× | 1.158× | 1.170× | 1.055× | 1.056× | 1.055× |

</details>

## Compiler changes and tuning

The [compiler](https://github.com/mech-lang/mech/blob/a7bb56c6901a407258e62c7fd2f42da38b1868f5/hosts/gpu/src/native_artifact/program/compact/grid_fusion/emit.rs) now computes each fixed neighbor
displacement relative to a row and shares the column offset. When a filter
selects every other cell along all three axes, it can emit the inner loop
as a separate [Cranelift function](https://github.com/mech-lang/mech/blob/a7bb56c6901a407258e62c7fd2f42da38b1868f5/hosts/gpu/src/native_artifact/program/compact/grid_fusion/leaf.rs) with recorded stack
and code sizes. The filter must cover complete periods. A power-of-two
side of at least four permits a bit mask at the wrapped columns. The
ordinary checked path remains available when the guards fail.

The [row buffers](https://github.com/mech-lang/mech/blob/a7bb56c6901a407258e62c7fd2f42da38b1868f5/hosts/gpu/src/native_artifact/program/compact/grid_fusion/tiles.rs) have eight unused FP64 slots between
successive scratch planes to reduce cache conflicts. The compiler charges
all 16 planes for the extra 1 KiB. We tried 64, 128 and 256 bytes of
spacing with A and B on the M1 and selected 64 for every eligible grid.
Class C was outside that tuning sweep. This choice is a performance
heuristic. Correctness depends on the bounds checks and disjoint storage.
The compiler uses the same spacing regardless of program name or class.

## Arithmetic and type checks

The source gives the center, face, edge and corner weights separate FP64
fields. The compiler follows field reads, array views and loop states,
checks dimensions and ownership, and bounds every original operation
before reusing storage. It preserves the grouping `u + (z + smooth(r - A z))`.

The [use analysis](https://github.com/mech-lang/mech/blob/a7bb56c6901a407258e62c7fd2f42da38b1868f5/hosts/gpu/src/native_artifact/program/compact/grid_fusion/sign.rs) allows an internal zero to change
sign only when every path discards the distinction. For example, both
signs square to positive zero in `r * r`. A returned signed array or
a use as a divisor blocks this proof. Skipping a zero-weight term also
requires a checked zero coefficient and finite bounds on the original
operations, including the term that disappears. No sum was reassociated.

NAS verification passed. Each Mech residual matched the original Mech
FP64 bits and agreed with NAS to relative tolerance 1e-8. Both CPU
revisions and the current hybrid Metal worker reproduced the archived
residual bits on 48 mixed and asymmetric cases and on class A.
The ratios here measure CPU execution. Metal ran as a correctness check.

## Full single-worker comparison

The initial pass ran NAS, compiled Mech and timed Mech on each class.
The other ten inputs retain their [earlier timings](../apple-m1-full-draft16/README.md).
Recompiling all 13 inputs at the [tested revision](https://github.com/mech-lang/mech/commit/a7bb56c6901a407258e62c7fd2f42da38b1868f5)
reproduced their timed machine code byte for byte.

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
| MultiGrid | A | NAS Fortran | 1.000× | 1.016× |
| MultiGrid | B | NAS Fortran | 1.000× | 0.845× |
| MultiGrid | C | NAS Fortran | 1.000× | 1.252× |

Here the first column of ratios uses the previous archived Mech time.
The second combines a separate pair of launches of the two Mech workers
on A and B during correctness testing. The last two columns keep this
initial Mech measurement fixed while varying the NAS measurement.

| Class | Previous Mech | Previous Mech in both orders | Prior NAS | Fresh NAS |
|---|---:|---:|---:|---:|
| A | 1.034× | 1.077× | 1.014× | 1.016× |
| B | 0.851× | 1.096× | 0.836× | 0.845× |
| C | 1.042× | — | 1.248× | 1.252× |

## Live array storage

The peak includes all live Mech arrays and scratch storage. Each class
kept the peak of the [previous streaming compiler](../apple-m1-grid-stream/README.md).
The reduction below is relative to [the compiler before streaming](../apple-m1-grid-states/README.md).
The host owns the input, shown separately. All sizes are MiB.

| Class | Side | Cycles | Input | Before streaming | Current peak | Reduction |
|---|---:|---:|---:|---:|---:|---:|
| A | 256 | 4 | 128 | 400 | 308 | 23.0% |
| B | 256 | 20 | 128 | 400 | 308 | 23.0% |
| C | 512 | 20 | 1024 | 3200 | 2464 | 23.0% |

All 18 class C launches in the paired runs recorded zero system swap-outs.
Memory compression was active during both NAS and Mech runs.

<details>
<summary>System memory counters in GiB</summary>

These changes span each initial run, including NAS, compilation and the
new Mech worker. A page can be compressed multiple times. Other processes
can also contribute to these system-wide counts.

| Class | Compressed | Decompressed | Swapped out | Swapped in |
|---|---:|---:|---:|---:|
| A | 0.000 | 0.260 | 0.000 | 0.043 |
| B | 0.000 | 0.195 | 0.000 | 0.032 |
| C | 35.094 | 33.295 | 0.000 | 0.010 |

These class C counters cover each launch separately, including input.
The order within each pair is the launch order.

| Pair | Worker | Compressed | Decompressed | Swapped out | Swapped in |
|---|---|---:|---:|---:|---:|
| 1 | NAS | 30.945 | 30.018 | 0.000 | 0.006 |
| 1 | Previous Mech | 5.438 | 4.733 | 0.000 | 0.002 |
| 1 | Current Mech | 6.916 | 6.259 | 0.000 | 0.000 |
| 1 | Current Mech | 4.121 | 3.503 | 0.000 | 0.015 |
| 1 | Previous Mech | 3.706 | 2.890 | 0.000 | 0.000 |
| 1 | NAS | 15.220 | 15.026 | 0.000 | 0.000 |
| 2 | NAS | 30.647 | 29.552 | 0.000 | 0.001 |
| 2 | Previous Mech | 2.595 | 2.081 | 0.000 | 0.000 |
| 2 | Current Mech | 4.713 | 4.106 | 0.000 | 0.000 |
| 2 | Current Mech | 3.654 | 3.192 | 0.000 | 0.000 |
| 2 | Previous Mech | 3.574 | 3.096 | 0.000 | 0.000 |
| 2 | NAS | 19.655 | 19.508 | 0.000 | 0.000 |
| 3 | NAS | 22.124 | 22.274 | 0.000 | 0.000 |
| 3 | Previous Mech | 3.161 | 2.380 | 0.000 | 0.000 |
| 3 | Current Mech | 4.658 | 3.574 | 0.000 | 0.043 |
| 3 | Current Mech | 4.824 | 3.908 | 0.000 | 0.001 |
| 3 | Previous Mech | 3.827 | 3.509 | 0.000 | 0.003 |
| 3 | NAS | 17.992 | 17.716 | 0.000 | 0.001 |

</details>

## Reproduction

Follow the [setup instructions](../apple-m1-full-draft16/README.md#reproduction)
for the M1 drivers and instrumented NAS executables. Set `mech` to
[the measured revision](https://github.com/mech-lang/mech/commit/a7bb56c6901a407258e62c7fd2f42da38b1868f5),
`previous` to [the earlier revision](https://github.com/mech-lang/mech/commit/9645eda82e2000df5aa7874bbb5fe4da81991645)
and `nas` to the directory containing the three NAS executables.
Run from the experiment directory.

```bash
out=$(mktemp -d)
python3 draft16_suite.py multigrid --source multigrid-typed \
  --mech "$mech" --native "$nas" --work "$out"
python3 grid_transfer_check.py --same-source --previous-archive apple-m1-grid-stream \
  --mech "$mech" --previous "$previous/target/release/examples/polybench_qualification" \
  --nas "$nas/mg.A.x" --work "$out"
python3 grid_transfer_report.py "$out"
python3 grid_repeat.py "$out" --previous "$out/checked/worker" \
  --current "$out/current/worker" --nas "$nas"
python3 grid_repeat.py "$out" --previous "$out/checked/worker" \
  --current "$out/current/worker" --nas "$nas" --add-pairs 4 4 2
python3 grid_repeat.py "$out" --csv > "$out/paired.csv"
python3 draft16_report.py "$out" --earlier results/apple-m1-full-draft16 --recompile "$mech"
python3 -m unittest -q test_grid_transfers test_draft16
```

The measured comparison reused the [archived worker](../apple-m1-grid-stream/grid-controls.json)
after checking its executable, machine code and source hashes. The
commands above rebuild it and check the machine code against the archive.
