# MultiGrid with exact reuse of partial sums

The compiler reuses floating-point expressions that recur on adjacent
planes of a periodic cube. The [Mech solver](../../multigrid-stencil.mec)
and [standalone host](../../m1/baselines/grid_worker.rs) are unchanged.
Each time is the mean of two calls on an Apple M1 with one CPU worker
and AC power. The speedup compares the [previous compiler](../apple-m1-periodic/README.md)
with the new compiler. The last column divides current Mech time by
fresh NAS Fortran time.

| Class | Grid | Cycles | Previous Mech (s) | Current Mech (s) | Mech speedup | NAS (s) | NAS speed vs. Mech |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 256³ | 4 | 0.499 | 0.452 | 1.10× | 0.382 | 1.18× |
| B | 256³ | 20 | 2.308 | 2.084 | 1.11× | 1.794 | 1.16× |
| C | 512³ | 20 | 30.132 | 27.336 | 1.10× | 16.128 | 1.69× |

[Raw timings and hashes](grid-mech.json) · [Compiler schedule](codegen.json) · [Correctness controls](controls.json) · [Diagnostics](diagnostics.json)

The previous report came from an earlier session. Class C puts pressure
on the machine's 8 GiB of RAM. The two Mech times were 27.255 and 27.418 s.
NAS took 18.249 and 14.008 s. These are small samples, especially
for estimating the Class C ratio.

## Sensitivity to run order

The two Class B reference calls took 1.916 and 1.672 s. To check the
effect of run order, we compared the previous compiler, the current
compiler and NAS in all six possible orders, using a new process each
time. The table shows the arithmetic means of the [six calls per
worker](order.json). Both tables use the time inside the solver.
These extra runs cover A and B only.

| Class | Previous Mech (s) | Current Mech (s) | NAS (s) | Mech speedup | NAS speed vs. Mech |
|---|---:|---:|---:|---:|---:|
| A | 0.495 | 0.450 | 0.381 | 1.10× | 1.18× |
| B | 2.305 | 2.089 | 1.661 | 1.10× | 1.26× |

## Which sums can be reused

At a fixed position within a plane, let `f(z)` denote an ordered
expression on that plane. At output plane `z` the loop saves `f(z+1)`.
The next plane can read it as its center expression. The following plane
can read it as its lower neighbor. At that point the slot is ready for
the next value. The first two planes of a block compute the full formula
to seed the buffers, including any periodic wrap.

Matching requires the same input array, relative positions, operators
and ordered operands. A subtraction, for example, keeps the same left
and right arguments. The compiler traces each candidate back from the
result to count the arithmetic it actually removes. Unmatched parts of
the expression keep their original operation order. The solver's three
residual maps each reuse two expressions and the two variable-size
smoothing maps each reuse one. The coarsest grid keeps the ordinary loop.

| Inner loop | Reused expressions | Vector additions before | Vector additions after | Vector loads before | Vector loads after |
|---|---:|---:|---:|---:|---:|
| Residual | 2 | 20 | 11 | 14 | 10 |
| Smoothing with final update | 1 | 19 | 13 | 18 | 11 |

Counts cover one steady-state pair of FP64 outputs in the finest-grid
loops. We checked the native instructions in the previous and current
objects with `objdump -d`. The new code uses up to 64 KiB of scratch
in an outlined function. The largest measured map frame including this
space was 66,224 bytes. The object grew from 161,552 to
181,136 bytes. The top-level `code_bytes` field is for
the entry function. Each range map now reports its own code and frame sizes.

## What still costs time

We ran two further Class B calls per process with macOS `/usr/bin/time -l`.
The previous worker retired 86.60 billion instructions and the new worker
retired 68.97 billion, a 20.4% reduction. The counters include
process setup and input reading. Separately, a 1 ms `sample` profile
found 972 of 1,420 samples (68.5%) in the five variable-size
residual and smoothing maps. The local symbols are `.Lfn11`, `.Lfn12`,
`.Lfn16`, `.Lfn17` and `.Lfn18`. These sample shares describe where
the worker spent time. They do not isolate the difference from NAS.

The compiler still writes and reads full grids between passes. On a
512³ grid one FP64 array occupies 1 GiB. Live numeric heap storage
still peaks at about 2.5 GiB plus the 1 GiB input. Reusing an expression
saves arithmetic while adding temporary loads and stores. It cannot
remove all the data movement between the solver's passes.

## Correctness

All six NAS runs passed verification. All three final Mech RMS residuals
matched the previous compiler bit for bit and agreed with NAS to a
relative tolerance of 10⁻⁸. Original and decoded artifacts for A, B and
C produced identical object bytes. The two executables also returned
identical RMS residuals on 40 additional inputs covering five grid sizes,
four cycle counts and two input distributions. The mixed-scale inputs
use exact binary exponent shifts from −60 through 60. These are checks
of the returned scalar. Separate compiler tests compare every output
cell of independent maps against scalar execution, including NaN
payloads, shifted starts, odd widths and a short final band.

## Reproduction

Use the [pinned toolchain and CFAL checkout](../apple-m1-baselines/README.md#reproduction)
and Mech revision `f3d94da9558a829bea899f477c8213d99cbb40f9`.
The previous compiler was `bb3d2a339e566136182dcd67b62914edf24c3848`.
Run from the experiment directory with `mech` and `cfal` set to the two
checkout paths.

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
python3 multigrid_report.py "$work" --baseline results/apple-m1-periodic
```

Set `previous` to the prior build's work directory to repeat the
independent comparisons. The order check uses the current NAS binaries
and their input files.

```sh
python3 multigrid_controls.py "$previous/multigrid/A/worker" "$work/multigrid/A/worker"
python3 multigrid_order_check.py "$previous" "$work"
```

Check the archived table with
`python3 multigrid_report.py results/apple-m1-partial-sums --baseline results/apple-m1-periodic`.
