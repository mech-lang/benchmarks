# MultiGrid with overlapping array reads

The compiler reuses values loaded by neighboring cells on little-endian
AArch64. It keeps the floating-point operations of each cell in their
original order. The [Mech program](../../multigrid-stencil.mec),
[host](../../m1/baselines/grid_worker.rs), data and timing boundaries
are unchanged. Both solvers ran with one CPU worker on an Apple M1
with 8 GiB of RAM and AC power.

## Comparison in both run orders

The [run order check](order.json) uses a fresh process for each observation.
For A and B we ran all six permutations of the previous compiler, new
compiler and NAS. For C we ran the current compiler and NAS three times
in each order. All three classes have six times per solver. The
times are arithmetic means. The last column divides current Mech time
by NAS time. A value of 1.00× means equal times.

| Class | Previous Mech (s) | Current Mech (s) | NAS (s) | Mech speedup | Mech time / NAS time |
|---|---:|---:|---:|---:|---:|
| A | 0.392 | 0.374 | 0.383 | 1.05× | 0.98× |
| B | 1.753 | 1.675 | 1.665 | 1.05× | 1.01× |
| C | — | 16.091 | 17.138 | — | 0.94× |

For C, the mean times with Mech first were 16.229 s for Mech and 17.467 s for NAS. With NAS first they
were 15.952 s for Mech and 16.810 s for NAS.

The following table gives medians and the full observed ranges in seconds.

| Class | Mech median | Mech range | NAS median | NAS range | Mech median / NAS median |
|---|---:|---:|---:|---:|---:|
| A | 0.374 | 0.372–0.377 | 0.382 | 0.380–0.394 | 0.98× |
| B | 1.673 | 1.668–1.686 | 1.665 | 1.655–1.676 | 1.00× |
| C | 16.011 | 15.656–16.746 | 17.249 | 15.914–17.903 | 0.93× |

Mech averaged 2.4% less time on A and 6.1% less on C. On B it took
9.7 ms more per solve, a gap of 0.58%. The median difference on B was
0.46%. Both B ranges overlap. On C, the six NAS times were all below
both NAS times in the two-call comparison. The balanced comparison
gives a more conservative estimate of the difference on this machine.

## Additional Class B runs

The initial 9.7 ms difference on B prompted a [longer comparison](class-b.json).
We fixed the sample count at 24 more calls per solver and alternated
which solver ran first. This check used the same executables, input and
timer boundaries as the original comparison. It excluded the previous
compiler. All 24 Mech residuals matched exactly and all NAS runs verified.

Times are in seconds. Each ratio divides the Mech statistic by its NAS
counterpart. The final row includes all 30 observations per solver from
the two balanced comparisons. It excludes development runs, process
diagnostics and the separate two-call comparison.

| B sample | Runs per solver | Mech mean | NAS mean | Mean ratio | Mech median | NAS median | Median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original comparison | 6 | 1.6746 | 1.6650 | 1.0058× | 1.6726 | 1.6650 | 1.0046× |
| Follow-up, Mech first | 12 | 1.6733 | 1.6570 | 1.0098× | 1.6726 | 1.6583 | 1.0086× |
| Follow-up, NAS first | 12 | 1.7089 | 1.6593 | 1.0299× | 1.6766 | 1.6608 | 1.0095× |
| Follow-up, both orders | 24 | 1.6911 | 1.6582 | 1.0199× | 1.6765 | 1.6597 | 1.0102× |
| All balanced B runs | 30 | 1.6878 | 1.6595 | 1.0171× | 1.6754 | 1.6602 | 1.0091× |

Across the 30 balanced observations Mech took 0.91% longer by median
and 1.71% longer by mean. The slowest Mech observation was 2.060 s and
is included in both statistics. NAS was faster in 28 of the 30
comparisons. The longer sample confirms a small gap on B.

We also tried unrolling the inner loop, sharing exceptional-value checks,
moving the scratch buffers and reusing sums across two consecutive rows.
Sharing sums reduced the steady residual loop from 76 to 66 instructions
for four outputs, but the measured Class B median increased. We kept
the original row schedule.

## Standard two-call comparison

This table compares the [previous compiler](../apple-m1-tiled-maps/README.md)
with [two new calls](grid-mech.json) per implementation and class. Each
Mech call starts with a fresh heap. NAS initializes its fields before its
timed region.

| Class | Grid | Cycles | Previous Mech (s) | Current Mech (s) | Mech speedup | NAS (s) | NAS speed vs. Mech |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 256³ | 4 | 0.387 | 0.378 | 1.03× | 0.385 | 0.98× |
| B | 256³ | 20 | 1.731 | 1.676 | 1.03× | 1.666 | 1.01× |
| C | 512³ | 20 | 16.728 | 15.752 | 1.06× | 22.784 | 0.69× |

The two C calls took 15.809 s and 15.695 s for Mech and 24.263 s and 21.304 s for NAS.

## What changed

### Periodic rows

For two outputs at positions `x` and `x+1`, the left and right reads
supply `[x-1, x]` and `[x+1, x+2]`. When the expression also needs the
center pair `[x, x+1]`, the compiler can extract the middle two words
from these registers. The same rule works across the periodic seam.
In the generated AArch64 code, vector loads per pair fell from ten to
eight in the two steady residual loops and from ten to nine in the
steady smoothing loop. Each removed load became a register extract.
The earlier [partial sum optimization](../apple-m1-partial-sums/README.md)
still shares identical ordered expressions between planes.

### Reads with stride two

Four consecutive outputs can read three overlapping streams from a
span of nine words.

| Stream | Input word offsets |
|---|---|
| Left | 0, 2, 4, 6 |
| Center | 1, 3, 5, 7 |
| Right | 2, 4, 6, 8 |

The [compiler report](codegen.json) marks two loops with
`overlapping_reads`. This indicates that the generated code includes
the guarded loop. It first proves that the selected path and all input
indices are valid for a run. If the three reads appear in center, left,
right order and their addresses are adjacent, the loop loads contiguous
pairs, rearranges their lanes, and evaluates the original expression.
The last pair ends at word 8. The new loop uses 27 instructions for
four outputs. The ordinary vector loop uses 24 instructions for two
outputs. Up to three remaining outputs use the scalar loop.
Short runs and different address spacings keep the prior
checked path.

Both changes depend on memory access patterns and the target architecture.
The compiler tests exercise different expressions and grid sizes.
The schedule keeps three tiled periodic maps. Adding a fourth
stage for interpolation gave inconsistent gains in development runs.

A separate [Class B profile](diagnostics.json) sampled the worker every
millisecond. The residual and smoothing loops accounted for 884 of
1,194 samples (74.0%). Restriction accounted for 107
samples and interpolation for 155. These sample counts describe
where this call spent time and are excluded from the timing tables.

## Separate process counters

Each [process measurement](diagnostics.json) is one additional call using
macOS `/usr/bin/time -l`. User and system time include input reading, heap
cleanup and process startup. The solver times above exclude these extra
runs.

| Class | Compiler | User (s) | System (s) | Page reclaims | Instructions (billions) |
|---|---|---:|---:|---:|---:|
| B | Previous | 1.72 | 0.05 | 36,559 | 30.65 |
| B | Current | 1.64 | 0.05 | 36,558 | 29.70 |
| C | Previous | 15.08 | 1.63 | 740,478 | 250.32 |
| C | Current | 14.71 | 1.38 | 684,368 | 241.35 |

## Correctness and reproduction

NAS verified all calls. Each Mech residual matched the previous Mech
result bit for bit and agreed with NAS within the established relative
tolerance of 10⁻⁸. The original and decoded native objects for all three
classes shared one byte hash. Peak live numeric payload stayed the same.
The [48 control cases](controls.json) cover asymmetric and mixed-scale
inputs at widths 4 through 128 and one, two, four or seven solver cycles.
Width 128 crosses both row and plane boundaries.

The compiler tests compare individual output words and error locations
against source-order execution. They cover short runs, nonadjacent
streams, an input ending at the last loaded word, both periodic edges,
signed zeros, infinities and different NaN payloads.

Use the [pinned toolchains](../apple-m1-baselines/README.md#reproduction)
and Mech revision `0e9eb95f237a86abd9658a1b1659e553af923d2c`.
The previous compiler was `9865a0ae9f2ff1ba8f425858f373f2725c68c5ca`.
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
python3 multigrid_report.py "$work" --baseline results/apple-m1-tiled-maps
python3 multigrid_controls.py --include-128 "$previous/multigrid/A/worker" "$work/multigrid/A/worker"
python3 multigrid_order_check.py --pair-c --c-pairs 3 "$previous" "$work"
python3 multigrid_order_check.py --head-to-head B --pairs 12 "$previous" "$work"
for root in "$previous" "$work"
do
  /usr/bin/time -l "$root/multigrid/B/worker" 256 20 1 < "$work/multigrid/B/rhs.bin"
  /usr/bin/time -l "$root/multigrid/C/worker" 512 20 1 < "$work/multigrid/C/rhs.bin"
done
```

Check the archived table with
`python3 multigrid_report.py results/apple-m1-overlapping-reads --baseline results/apple-m1-tiled-maps`.
