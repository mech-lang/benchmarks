# Recursive Quickhull against SaC on Apple M1

The [48-line Mech program](../../quickhull-recursive-filters.mec) ran each
100-million-point input with one CPU worker. The same compiled object
handled all three shapes and 65 small controls. It calls `edge` recursively
and expresses the candidate sets as two filtered comprehensions. The
[compiler](https://github.com/mech-lang/mech/commit/66e7422080b2ee865cde1238ec3bb526c846a0cb)
can compute both filters and their ordered maxima together.

## Fresh measurements

Each ratio divides SaC kernel time by Mech kernel time. **Above 1 favors
Mech.** The headline is the ratio of the two means for first invocations.
Each pair starts fresh processes in the indicated order. The last column
uses Mech's second invocation in each process and the same SaC samples.

| Input | First calls | SaC first | Mech first | Mech repeat |
|---|---:|---:|---:|---:|
| circle | **3.731×** | 3.595× | 3.874× | 4.177× |
| rectangle | **3.834×** | 4.180× | 3.546× | 4.741× |
| quadratic | **1.168×** | 1.189× | 1.147× | 1.191× |

The [runner](../../hull_fusion.py) used the [corrected SaC executable](../apple-m1-full/README.md#additional-one-worker-timings)
from the earlier study. It checks hashes of that executable, its source,
the input converter, the generated points and the reference vertices.
Both timers exclude input loading and output serialization. SaC times
one invocation per process. Mech saves and checks both output files
from every launch. All 12 processes ran serially on AC power.
The system recorded no swap-outs during any launch.

Two pairs per input show how launch order affected these runs. They give
limited evidence about longer-term timing variability.

Every Mech call matched the ordered PBBS indices byte for byte, including
548,157 indices on quadratic. Circle and rectangle matched the complete
SaC coordinate sequences. **Quadratic is a geometric comparison.** SaC
returned 548,152 vertices. Removing collinear intermediate vertices from
both sequences left the same 547,348 corners in order. The runner also
checked the unmodified SaC output against its previous hash.

The [launch records](paired.json) include first calls, repeats, VM counters,
executable hashes, frame sizes, scan metadata and controls. The
[validated ratios](ratios.csv) keep both orders separately.

## Where the regression happened

The [fixed-source comparisons](diagnostic.json) score the second call
in each fresh process after one warmup. Each build ran twice, once in
each launch order. Each comparison holds the Mech source and host code
constant. These are separate experiments from the SaC measurements.

| Input | Checked / early, 16 generated levels | Previous / new, unchanged 84 lines |
|---|---:|---:|
| circle | 1.867× | 1.976× |
| rectangle | 1.947× | 2.091× |
| quadratic | 1.459× | 1.525× |

The first column uses the [early worker](../apple-m1-full/quickhull-packed.json)
and the same expanded source compiled on the [previous branch revision](https://github.com/mech-lang/mech/commit/c2148fe0a186abd78d0f051d3ef85162a41930a1).
The latter reproduced the [Draft 16 worker](../apple-m1-full-draft16/quickhull.json)
byte for byte. This slowdown was already present with manual expansion.
The [finite checks](https://github.com/mech-lang/mech/commit/93221b5bb094d437f2303200bcc619ec990070e0)
prevent a scalar or SIMD scan from passing an invalid intermediate result.

The second column uses the identical [84-line source](../../quickhull-recursive-packed.mec)
before and after the change. That program already builds both
partitions and tracks their winners together. Its new machine code
matched the build that enabled only the finite-value proof, byte for byte.

The compiler now propagates bounds
from exact unsigned 32-bit loads through FP64 expressions. Its conservative
bounds for a coordinate difference, product and subtraction of products
are respectively 2³³, 2⁶⁶ and 2⁶⁷. Each fits in FP64. Only redundant
finite checks disappear. The compiler preserves operation order and
rounding, and keeps checks where a bound is missing, including division.

## How the shorter program works

The source shrank from 84 to 48 lines by removing explicit scan states
for partitioning and tracking the two winners. Both counts exclude comments and blank lines. The
[26-line FP64 example](../../quickhull-recursive.mec) breaks ties
lexicographically. The timed program stores packed indices and keeps the
last maximum in input order, matching the PBBS reference. It filters
the input range directly at the root, avoiding a separate list of
100 million indices.

The compiler checks that the producer and consumer use the same score,
matrix, immutable captures and row order. A minimum can follow a filter that
keeps low scores, and a maximum can follow one that keeps high scores. Strict and
inclusive tests retain their original tie behavior. The consumer checks
the initial cursor and score before using a saved result. Missing winners
keep the original seed. Two adjacent independent producers can share
the input stream when the range or index array agrees. Failed speculative
scans discard private buffers and fall back to the original checked path.
No compiler rule refers to the geometry, source names or input sizes.

The compiler reserves room for every candidate in each output. This
costs more peak live array capacity than the explicit estimates in the
84-line program. Figures exclude input storage, native stack, allocator
overhead and other process memory. The checked recursion limit is 24
and the reported stack bound is 26,416 bytes.

| Input | 84 lines, MiB | 48 lines, MiB | Increase |
|---|---:|---:|---:|
| circle | 994.0 | 1,132.6 | 13.9% |
| rectangle | 964.1 | 1,084.8 | 12.5% |
| quadratic | 920.9 | 1,473.5 | 60.0% |

## Reproduction

Use the [M1 driver build](../apple-m1-full-draft16/README.md#reproduction)
with a clean checkout of the linked compiler commit. The benchmark runner
uses Mech's own Cranelift output and verifies that decoding yields identical
object bytes. The Rust worker transports data and checks the result.
Set `cfal` to the pinned CFAL checkout, `pbbs` to the directory containing
`gen_points` and each dataset's `vertices-0.bin`, and `sac` to the
[additional language build](../apple-m1-full/README.md#additional-language-runs)
containing the original study's corrected `hull` and `hull.sac`. Allow
about 7 GiB free including the 4 GiB safety margin. Run from the experiment
directory.

```bash
out=$(mktemp -d)
driver="$mech/target/release/examples/polybench_qualification"
python3 "$mech/scripts/test-indexed-scans.py" "$driver"
python3 hull_fusion.py --mech "$mech" --cfal "$cfal" --native "$pbbs" --sac "$sac" --work "$out"
python3 hull_fusion_report.py "$out/paired.json" > "$out/ratios.csv"
python3 -m unittest -q test_hull_fusion
```
