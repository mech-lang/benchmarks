# MultiGrid with tiled periodic maps

The compiler can now run a group of three dependent array maps on a small
part of a grid before moving on to the next part. It can also compute
both phases of a twofold expansion together. The [Mech program](../../multigrid-stencil.mec),
[host](../../m1/baselines/grid_worker.rs), inputs and timing boundaries
are unchanged. These runs used one CPU worker on an Apple M1 with 8 GiB
of RAM and AC power.

## Comparison in both run orders

The [run order check](order.json) uses a fresh process for each observation.
For A and B we ran all six permutations of the previous compiler, new
compiler and NAS. For C we ran both orders of new Mech and NAS. The
times are arithmetic means. The last column divides current Mech time
by NAS time. A value of 1.00× means equal times.

| Class | Previous Mech (s) | Current Mech (s) | NAS (s) | Mech speedup | Mech time / NAS time |
|---|---:|---:|---:|---:|---:|
| A | 0.418 | 0.389 | 0.381 | 1.07× | 1.02× |
| B | 1.899 | 1.731 | 1.670 | 1.10× | 1.04× |
| C | — | 16.783 | 17.048 | — | 0.98× |

For C, running Mech first gave 17.070 s for Mech and 18.689 s for NAS. Running NAS first gave 16.496 s for Mech and 15.406 s for NAS.
Two observations per implementation give limited precision on this grid.
On average, C was slightly faster than NAS in the balanced comparison
and slightly slower in the two-call comparison below. The run-order
variation exceeds either difference. Both comparisons leave a gap of
about 2% for A and 4% for B.

## Standard two-call comparison

This table compares the [previous compiler](../apple-m1-row-reuse/README.md)
with [two new calls](grid-mech.json) per implementation and class. Each
Mech call starts with a fresh heap. NAS initializes its fields before its
timed region.

| Class | Grid | Cycles | Previous Mech (s) | Current Mech (s) | Mech speedup | NAS (s) | NAS speed vs. Mech |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 256³ | 4 | 0.425 | 0.387 | 1.10× | 0.380 | 1.02× |
| B | 256³ | 20 | 1.913 | 1.731 | 1.11× | 1.668 | 1.04× |
| C | 512³ | 20 | 17.987 | 16.728 | 1.08× | 16.222 | 1.03× |

The two C calls took 16.666 s and 16.790 s for Mech and 18.432 s and 14.012 s for NAS.

## What changed

The [compiler report](codegen.json) contains three windowed loops alongside
the existing whole-grid loops. In this program, a residual feeds a
smoothing step and the updated solution feeds another residual. A
stencil read is an array access at a fixed displacement from the cell
being computed. The compiler checks the displacements at the edges of
the grid as well as in its interior.

* The first stage processes full rows in blocks of eight rows and 64
  planes. The next two stages trail by one and two rows and planes.
  At a periodic boundary they delay the low coordinates until the last
  block. Each stage visits each cell once.
* Both buffers stay live. A write can replace an old value only after all
  adjacent reads have finished. A fixed read of a changing grid, a shared
  temporary or a shape mismatch prevents this optimization. In-place
  writes repair exceptional pairs before storing either lane. Private
  outputs can replay just the current window.
* Six expansion maps use the same samples for two output phases. The
  compiler derives the two read patterns from the index arithmetic and
  branch conditions, including the wrap to the previous sample. It keeps
  the source operation order for each phase and still materializes the
  intermediate grids.
* Packed nonfinite checks track the largest exponent in each lane with
  integer operations. This changes when the comparison executes and
  leaves the computed floating-point words untouched.

A separate [Class B profile](diagnostics.json) sampled the worker every
millisecond. The residual and smoothing loops accounted for 923 of
1,266 samples (72.9%). Restriction accounted for 133
samples and interpolation for 169. These sample counts describe
where this call spent time and are excluded from the timing tables.

## Separate process counters

Each [process measurement](diagnostics.json) is one additional call using
macOS `/usr/bin/time -l`. User and system time include input reading, heap
cleanup and process startup. The solver times above exclude these extra
runs.

| Class | Compiler | User (s) | System (s) | Page reclaims | Instructions (billions) |
|---|---|---:|---:|---:|---:|
| B | Previous | 1.86 | 0.04 | 36,558 | 33.22 |
| B | Current | 1.69 | 0.04 | 36,549 | 30.65 |
| C | Previous | 16.09 | 1.43 | 663,067 | 270.06 |
| C | Current | 14.91 | 1.46 | 706,655 | 249.49 |

## Correctness and reproduction

NAS verified all calls. Each Mech residual matched the previous Mech
result bit for bit and agreed with NAS within the established relative
tolerance of 10⁻⁸. The original and decoded native objects for all three
classes shared one byte hash. Peak live numeric payload stayed the same.
The [48 control cases](controls.json) cover asymmetric and mixed-scale
inputs at widths 4 through 128 and one, two, four or seven solver cycles.
Width 128 crosses both row and plane boundaries.

The compiler tests compare every word of both outputs of a different
three-map program with source-order execution. Cases include clipped
tiles, signed zero, infinities and distinct NaN payloads. Other cases
check that shared inputs and unsupported indexing keep the ordinary loop.

Use the [pinned toolchains](../apple-m1-baselines/README.md#reproduction)
and Mech revision `9865a0ae9f2ff1ba8f425858f373f2725c68c5ca`.
The previous compiler was `0269b5524856f3f69da14527ffeaeaec00c1235c`.
Set `mech` and `cfal` to their respective checkout paths and `previous`
to the previous compiler's work directory. From the experiment directory run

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
python3 multigrid_report.py "$work" --baseline results/apple-m1-row-reuse
python3 multigrid_controls.py --include-128 "$previous/multigrid/A/worker" "$work/multigrid/A/worker"
python3 multigrid_order_check.py --pair-c "$previous" "$work"
for root in "$previous" "$work"
do
  /usr/bin/time -l "$root/multigrid/B/worker" 256 20 1 < "$work/multigrid/B/rhs.bin"
  /usr/bin/time -l "$root/multigrid/C/worker" 512 20 1 < "$work/multigrid/C/rhs.bin"
done
```

Check the archived table with
`python3 multigrid_report.py results/apple-m1-tiled-maps --baseline results/apple-m1-row-reuse`.
