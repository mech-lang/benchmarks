# Streamed periodic grids on Apple M1

The [same typed Mech program](../../multigrid-typed.mec) used **23% less
peak array storage** on all three classes. The one-worker NAS Fortran
times divided by the Mech times were **0.977× on A, 0.995× on B and 1.173× on C**
across two launch orders. Above one favors Mech.

[All 13 ratios](ratios.csv) · [MultiGrid runs](multigrid.json) · [Launch orders](order-repeat.json) · [Correctness controls](grid-controls.json) · [Machine code hashes](objects.json) · [Previous comparison](../apple-m1-grid-states/README.md)

## Repeating the three programs in reverse order

We timed NAS, the previous Mech worker and the current Mech worker, then
ran them in reverse order with the same input and no compilation between
workers. Each pair of columns divides the named worker's time by the new
Mech time in that order. Each combined column divides the two totals.
Only two observations per worker enter each combined ratio.

| Class | NAS first | NAS last | NAS combined | Previous before current | Previous after current | Previous combined |
|---|---:|---:|---:|---:|---:|---:|
| A | 0.981× | 0.972× | 0.977× | 1.174× | 1.163× | 1.168× |
| B | 0.999× | 0.992× | 0.995× | 1.153× | 1.162× | 1.157× |
| C | 1.269× | 1.075× | 1.173× | 1.652× | 1.424× | 1.539× |

## Live array storage

The peak counts live Mech arrays including the temporary row storage.
The input belongs to the host and is shown separately. The sizes are MiB.
The CPU ran the same compiled object for all three classes.

| Class | Side | Cycles | Input | Previous peak | Current peak | Reduction |
|---|---:|---:|---:|---:|---:|---:|
| A | 256 | 4 | 128 | 400 | 308 | 23.0% |
| B | 256 | 20 | 128 | 400 | 308 | 23.0% |
| C | 512 | 20 | 1024 | 3200 | 2464 | 23.0% |

The following system-wide counter changes in GiB cover each class C
process separately, including launch and input. A page can be compressed
more than once. Other processes can contribute to these counters.

| Worker | Compressed | Decompressed | Swapped out | Swapped in |
|---|---:|---:|---:|---:|
| NAS | 31.077 | 30.065 | 0.000 | 0.001 |
| Previous Mech | 25.733 | 23.714 | 0.803 | 0.127 |
| Current Mech | 2.889 | 2.768 | 0.000 | 0.044 |
| Current Mech | 2.279 | 2.194 | 0.000 | 0.009 |
| Previous Mech | 14.639 | 12.723 | 0.256 | 0.078 |
| NAS | 8.048 | 8.134 | 0.000 | 0.042 |

## Full single-worker comparison

These are the initial timings, separate from the repeat above. Each
MultiGrid class ran NAS first, then compiled and ran Mech. The other ten
inputs retain their [earlier measurements](../apple-m1-full-draft16/README.md).
Recompiling all 13 inputs with the [tested revision](https://github.com/mech-lang/mech/commit/9645eda82e2000df5aa7874bbb5fe4da81991645)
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
| MultiGrid | A | NAS Fortran | 1.000× | 0.980× |
| MultiGrid | B | NAS Fortran | 1.000× | 0.982× |
| MultiGrid | C | NAS Fortran | 1.000× | 1.198× |

The next table isolates the compiler change. The first column of ratios
uses the previous archived Mech timings. The paired column combines
two additional launches of each Mech worker on A and B. The last two
columns hold the new Mech time fixed while varying the NAS measurement.

| Class | Previous Mech | Previous Mech in both orders | Prior NAS | Fresh NAS |
|---|---:|---:|---:|---:|
| A | 1.182× | 1.155× | 0.997× | 0.980× |
| B | 1.131× | 1.148× | 0.987× | 0.982× |
| C | 2.057× | — | 1.188× | 1.198× |

These system-wide counter changes in GiB span each initial full run,
including the native reference, compilation and the new Mech worker.

| Class | Compressed | Decompressed | Swapped out | Swapped in |
|---|---:|---:|---:|---:|
| A | 0.000 | 0.448 | 0.000 | 0.011 |
| B | 0.000 | 0.077 | 0.000 | 0.001 |
| C | 40.596 | 39.114 | 0.000 | 0.002 |

## What the compiler proves

The [streaming check](https://github.com/mech-lang/mech/blob/9645eda82e2000df5aa7874bbb5fe4da81991645/hosts/gpu/src/native_artifact/program/compact/grid_fusion/stream.rs) follows a periodic expansion
and two maps over the same checked cube. Only the immediately preceding
producer may supply shifted cells. Any other grid must be read pointwise.
The compiler verifies which values stay private and checks every external
view, the output's exclusive ownership, disjoint memory and the arithmetic
bounds before reusing storage. A failed check leaves the original path
available. The [row schedule](https://github.com/mech-lang/mech/blob/9645eda82e2000df5aa7874bbb5fe4da81991645/hosts/gpu/src/native_artifact/program/compact/grid_fusion/tiles.rs) keeps four rotating planes
per intermediate and banks for partial sums. Its working space is linear
in the side length for a fixed band width.

The [zero-sign proof](https://github.com/mech-lang/mech/blob/9645eda82e2000df5aa7874bbb5fe4da81991645/hosts/gpu/src/native_artifact/program/compact/grid_fusion/sign.rs) follows uses through typed records,
tail states, collections and checked arithmetic. A square produces the same
bits for either sign of zero. Only when every path discards the distinction
can the compiler omit a zero-weight term or an addition of zero from
[expansion](https://github.com/mech-lang/mech/blob/9645eda82e2000df5aa7874bbb5fe4da81991645/hosts/gpu/src/native_artifact/program/compact/grid_fusion/phases.rs). It checks the actual weight and the
finiteness of the original operations. This permits a private zero to
change sign. A returned array or a use as a divisor blocks the proof.
No sum is reassociated.

The NAS runs verified successfully. Every full Mech residual matched
the original Mech FP64 bits and agreed with NAS within a relative
tolerance of 1e-8. Both CPU revisions and the current hybrid Metal
worker matched the archived residual bits on 48 mixed and asymmetric
cases and on class A. Metal was used for correctness checks only.

## Reproduction

Follow the [setup instructions](../apple-m1-full-draft16/README.md#reproduction)
for the M1 drivers and instrumented NAS executables. Set `mech` to
[the measured revision](https://github.com/mech-lang/mech/commit/9645eda82e2000df5aa7874bbb5fe4da81991645),
`previous` to [the earlier revision](https://github.com/mech-lang/mech/commit/2cd9906680bf7fcaff958822f02e6eb35fdc0f34)
and `nas` to the directory containing the three NAS executables.
Run from the experiment directory.

```bash
out=$(mktemp -d)
python3 draft16_suite.py multigrid --source multigrid-typed \
  --mech "$mech" --native "$nas" --work "$out"
python3 grid_transfer_check.py --same-source --previous-archive apple-m1-grid-states \
  --mech "$mech" --previous "$previous/target/release/examples/polybench_qualification" \
  --nas "$nas/mg.A.x" --work "$out"
python3 grid_transfer_report.py "$out"
python3 grid_repeat.py "$out" --previous "$out/checked/worker" \
  --current "$out/current/worker" --nas "$nas"
python3 draft16_report.py "$out" --earlier results/apple-m1-full-draft16 --recompile "$mech"
python3 -m unittest -q test_grid_transfers test_draft16
```

The measured comparison reused the [archived worker](../apple-m1-grid-states/grid-controls.json)
after checking its executable, machine code and source hashes. The
commands above rebuild it and check the machine code against the archive.
