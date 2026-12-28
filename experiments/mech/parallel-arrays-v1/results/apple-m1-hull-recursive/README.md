# Recursive Quickhull on Apple M1

The [packed recursive program](../../quickhull-recursive-packed.mec) finished
ahead of PBBS C++ on all three 100-million-point inputs with one CPU worker.
The runner compiled the source as written. Each nonempty edge splits its
candidates and calls the same function twice.

[Checked runs](quickhull.json) · [13-input matrix](ratios.csv) · [Recompiled objects](objects.json) · [Earlier expanded version](../apple-m1-full-draft16/quickhull.json)

## Relative performance

Mech is **1.000×**. Each ratio divides the mean PBBS time by the mean
recursive Mech time. Higher values favor Mech. The last column holds the
earlier PBBS time fixed so a slower control cannot explain the result.

| Input | Vertices | Mech first | PBBS first | Both orders | Earlier PBBS |
|---|---:|---:|---:|---:|---:|
| circle | 1,681 | 1.762× | 2.018× | **1.888×** | 1.862× |
| rectangle | 49 | 1.682× | 1.452× | **1.566×** | 1.552× |
| quadratic | 548,157 | 3.089× | 3.008× | **3.049×** | 3.075× |

We ran each pair in both orders. Circle and quadratic began with Mech.
Rectangle began with PBBS. Each launch used one untimed warmup and two
timed calls. The combined column uses all four timed calls per program.
These are local measurements on an 8 GB M1 running on AC power. We recorded
system-wide swap and compression counters around every launch. They
include other applications. macOS reported 285.75 MiB of swap-outs during
the first quadratic PBBS launch. The reverse pair had zero swap-outs and
measured 3.008×. We retained both pairs. Two orders show variation but give
little information about longer-term variability.

Each timed call starts with its points in memory. We kept the existing
[PBBS executable](../apple-m1-baselines/hull-mech.json) and
[Mech host](../../m1/baselines/packed_hull_worker.rs). Mech reads packed
u32 coordinate pairs and converts coordinates to FP64 in the timed
program. PBBS loads its point representation before timing. File I/O and
output conversion are outside both timers. Every timed result and every
Mech warmup matched the archived ordered vertex indices byte for byte
after converting one-based Mech indices to zero-based u32. The same Mech
object also matched [65 earlier checks](../apple-m1-ordered-scans/controls.json)
on duplicates, lines, plateaus, wide coordinates and curves.

## What changed

The previous [template](../../quickhull-packed.mec) had 142 nonblank,
noncomment lines. The runner generated 16 traversal levels and compiled
712 lines including the fallback stack. The new source has 84 lines by
the same count. It contains one recursive definition, no generated levels
and no explicit traversal stack. The [26-line FP64 example](../../quickhull-recursive.mec)
has a different pivot rule and serves as a [separate correctness check](short.json).
Its single object passed the square, line and irregular split cases. It
also agreed with the CFAL Futhark reference on all three distributions
at 1,024 points. Only the packed program has full-size measurements.

Simply disabling the old expansion left one traversal level and a fallback
that widened all remaining IDs and maintained an explicit stack. We stopped
an exploratory quadratic run on that path during its warmup. It contributes
no samples to the comparison.

The root scans points directly so it never allocates a 100-million-element
list of initial indices. The recursive function receives a typed row of
candidate IDs. A scan builds two stable lists and tracks the last maximum
on each side. The capacity estimates only reserve space. Either list can
grow. The host checks the input count, so every one-based position fits
in u32. Coordinates widen before subtraction. Both directed areas keep
the original FP64 operation order and strict positive test.

[Mech's compact CPU compiler](https://github.com/mech-lang/mech/commit/c2148fe0a186abd78d0f051d3ef85162a41930a1)
can now pass arrays and captured values through non-tail self-calls.
Cranelift emits a local function for each of the two root call sites.
Each body calls itself at runtime. The ordinary checked indexed scan can
run inside either function, reusing fixed inputs across the loop. Its
usual bounds checks and fallback still apply. The compiler uses no
benchmark names, point counts or geometric assumptions.

The existing recursion limit permits 24 nested calls beneath the initial
activation. The stack bound here is 28,816 bytes including the caller.
An input that needs a deeper call fails before publishing a result.
These measurements establish that all three inputs fit. They do not
establish that every 100-million-point input will fit. The
[compiler tests](https://github.com/mech-lang/mech/blob/c2148fe0a186abd78d0f051d3ef85162a41930a1/scripts/test-compact-recursion.py)
exercise aliasing, two recursive branches, captured arrays, depth
exhaustion and a failing array read independently of geometry.

## Comparison with the expanded program

The time column divides the archived expanded Mech time by the new
recursive Mech time. A value below one means the expanded run was faster.
Those measurements came from different sessions. Only PBBS and the new
program ran together here. Peak live array storage excludes the input,
native stack, allocator overhead and process memory.

| Input | Expanded / recursive | Expanded MiB | Recursive MiB | Reduction |
|---|---:|---:|---:|---:|
| circle | 0.959× | 1051.9 | 994.0 | 5.5% |
| rectangle | 0.926× | 972.1 | 964.1 | 0.8% |
| quadratic | 1.032× | 1302.4 | 920.9 | 29.3% |

The [full matrix](ratios.csv) retains the seven N-body and attention
measurements from [Draft 16](../apple-m1-full-draft16/README.md) and the
three initial [grid layout measurements](../apple-m1-grid-layout/README.md).
The latter include the 0.845× Class B result. The [paired grid repeats](../apple-m1-grid-layout/paired.csv)
are reported separately. Only Quickhull was retimed here. Recompilation
checked machine code for all 13 rows using the new compiler. For the three
full point clouds a four-row input produced the same object hash.

## Reproduction

Follow the [M1 driver and baseline setup](../apple-m1-full-draft16/README.md#reproduction)
using the compiler revision above. Set `mech` to the clean checkout,
`pbbs` to the directory with `gen_points` and `hull`, and `cfal` to the
pinned CFAL checkout. Run from the experiment directory.

```bash
out=$(mktemp -d)
driver="$mech/target/release/examples/polybench_qualification"
python3 "$mech/scripts/test-compact-recursion.py" "$driver"
python3 draft16_suite.py quickhull --mech "$mech" --native "$pbbs" --work "$out"
python3 draft16_report.py "$out" --earlier results/apple-m1-grid-layout \
  --earlier results/apple-m1-full-draft16 --recompile "$mech"
python3 -m unittest -q test_draft16 test_recursive_hull
```

To run the separate FP64 example on the small controls with the Futhark
reference, use the same Mech compiler and run the following command.

```bash
python3 compact.py --mech "$mech" --driver "$driver" --cfal "$cfal" \
  --samples 2 --output "$out/short.json" quickhull-recursive
```
