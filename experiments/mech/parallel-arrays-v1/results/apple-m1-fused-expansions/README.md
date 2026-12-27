# MultiGrid with fused expansion passes

The compiler fuses two consecutive array expansions. The second pass
uses the first pass's rounded values directly, saving a full write and
read of an intermediate grid.
The [Mech program](../../multigrid-stencil.mec),
[host](../../m1/baselines/grid_worker.rs), data and timing boundaries
are unchanged. Both solvers ran with one CPU worker on an Apple M1
with 8 GiB of RAM and AC power.

## Direct compiler comparison

For each class, both Mech builds and NAS ran once in each of the six
possible orders. A and B use the [original six orders](order.json).
For C we ran [six additional orders](class-c.json) to include the older
compiler. Between sessions we released cached copies of the benchmark
inputs. Each solve used a fresh process. The change column compares
the two Mech means directly, independent of the NAS time. Both ratios
use the same NAS mean for that class. A smaller ratio is better.
A value of 1.00× indicates equal mean times.

| Class | Old Mech (s) | New Mech (s) | NAS (s) | Mech time change | New faster than old | Old / NAS | New / NAS |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 0.377 | 0.367 | 0.380 | -2.57% | 6/6 | 0.991× | 0.966× |
| B | 1.669 | 1.651 | 1.668 | -1.08% | 5/6 | 1.001× | 0.990× |
| C | 15.917 | 15.658 | 17.799 | -1.63% | 4/6 | 0.894× | 0.880× |

On C, mean solve time fell by 0.259 s. The median fell
from 15.798 s to 15.709 s, a difference of 0.56%. The ranges overlap,
and two of the six orders favored the old compiler. These runs suggest
a small improvement on C. The larger gap between either Mech build and
NAS is sensitive to the control time.

NAS had a median of 17.125 s, giving a median ratio of 0.917× on C.
With the least compression during NAS execution, NAS took 15.957 s
and the new compiler took 15.983 s. With the most compression during
NAS execution, NAS took 22.362 s. No pages were swapped out during
any of the 18 process measurements. We included every run.

The C rows below show solve times in seconds and compression in GiB
for each full process. We read system-wide `vm_stat` counters immediately
before launch and after exit. These counts include startup and input
handling, unlike the solve times. They can include repeated compression
of the same pages and activity from other applications.

| Run order | Old (s) | New (s) | NAS (s) | Old (GiB) | New (GiB) | NAS (GiB) |
|---|---:|---:|---:|---:|---:|---:|
| Old → New → NAS | 16.567 | 15.656 | 17.237 | 6.67 | 6.84 | 19.03 |
| Old → NAS → New | 15.667 | 15.763 | 16.818 | 5.24 | 6.52 | 18.59 |
| New → Old → NAS | 15.830 | 15.818 | 17.013 | 5.49 | 6.86 | 19.59 |
| New → NAS → Old | 15.993 | 15.335 | 22.362 | 5.56 | 5.67 | 53.84 |
| NAS → Old → New | 15.677 | 15.393 | 17.407 | 5.12 | 5.29 | 17.71 |
| NAS → New → Old | 15.766 | 15.983 | 15.957 | 5.15 | 7.37 | 16.21 |

## Original comparison in both run orders

The initial [run order check](order.json) uses a fresh process for each observation.
For A and B we ran all six permutations of the previous compiler, new
compiler and NAS. For C we ran the current compiler and NAS three times
in each order. This gives six observations per solver on each class.
The table shows arithmetic means. The last column divides current Mech time
by NAS time. A value of 1.00× means equal times.

| Class | Previous Mech (s) | Current Mech (s) | NAS (s) | Mech speedup | Mech time / NAS time |
|---|---:|---:|---:|---:|---:|
| A | 0.377 | 0.367 | 0.380 | 1.03× | 0.97× |
| B | 1.669 | 1.651 | 1.668 | 1.01× | 0.99× |
| C | — | 15.585 | 18.163 | — | 0.86× |

For C, the mean times with Mech first were 15.687 s for Mech and 19.127 s for NAS. With NAS first they
were 15.483 s for Mech and 17.198 s for NAS.

The following table gives medians and the full observed ranges in seconds.

| Class | Mech median | Mech range | NAS median | NAS range | Mech median / NAS median |
|---|---:|---:|---:|---:|---:|
| A | 0.367 | 0.363–0.371 | 0.381 | 0.376–0.382 | 0.96× |
| B | 1.647 | 1.640–1.677 | 1.666 | 1.654–1.685 | 0.99× |
| C | 15.541 | 15.340–15.980 | 17.519 | 14.932–22.344 | 0.89× |

A and B include a direct comparison with the previous compiler under
the same conditions. Mech used 2.6% less time on A and 1.1% less on B.
On A, all six current times were below all six previous times. On B,
the current compiler was faster than the previous one in five of six
orders. Neither comparison relies on the NAS time.

C is more sensitive to memory pressure. The NAS time varied by 7.4 s
across these six solves. The two NAS runs with the least observed
compression took 14.932 s and 15.484 s. Mech took 15.400 s and 15.340 s
in those pairs. We kept all six pairs in the aggregate and ran a
separate three-way check above to measure the compiler change directly.

## How much did the NAS time change?

The NAS executables, inputs, CPU worker count and solver timing boundaries
match the [earlier comparison](../apple-m1-overlapping-reads/order.json).
These are the two sessions' six-run means in seconds. The middle ratio
holds the earlier NAS mean fixed so the only change from the first
ratio is the Mech time. This is a sensitivity check across sessions.

| Class | Earlier Mech | New Mech | Earlier NAS | New NAS | Earlier ratio | New Mech / earlier NAS | New ratio |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 0.374 | 0.367 | 0.383 | 0.380 | 0.976× | 0.957× | 0.966× |
| B | 1.675 | 1.651 | 1.665 | 1.668 | 1.006× | 0.992× | 0.990× |
| C | 16.091 | 15.585 | 17.138 | 18.163 | 0.939× | 0.909× | 0.858× |

A improved even as NAS ran faster. On B, Mech took 23.6 ms less and NAS
took 2.6 ms more. On C, Mech took 0.505 s less and NAS took 1.025 s more.
In this calculation the higher NAS time accounts for about 64% of the
change in the C ratio. The direct comparison above uses both Mech
versions in the same session.

## Longer Class B comparison

On the [previous compiler](../apple-m1-overlapping-reads/README.md#additional-class-b-runs)
B took 0.91% longer than NAS by median across 30 balanced observations.
We repeated that protocol with the new compiler, including [24 more calls
per solver](class-b.json) in alternating order. All calls use the same
executables as the six-run comparison above. Every Mech residual matched
the previous compiler and every NAS call verified.

All times are in seconds. The last row combines the six-run comparison
and the 24 alternating calls. It excludes development runs, profiles
and the separate two-call comparison.

| B sample | Runs per solver | Mech mean | NAS mean | Mean ratio | Mech median | NAS median | Median ratio |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original comparison | 6 | 1.6510 | 1.6676 | 0.9901× | 1.6466 | 1.6663 | 0.9881× |
| Follow-up, Mech first | 12 | 1.6683 | 1.6679 | 1.0002× | 1.6514 | 1.6682 | 0.9899× |
| Follow-up, NAS first | 12 | 1.6657 | 1.6723 | 0.9961× | 1.6542 | 1.6683 | 0.9915× |
| Follow-up, both orders | 24 | 1.6670 | 1.6701 | 0.9981× | 1.6527 | 1.6683 | 0.9906× |
| All balanced B runs | 30 | 1.6638 | 1.6696 | 0.9965× | 1.6508 | 1.6683 | 0.9895× |

Mech was faster in 27 of the 30 comparisons. Its median time fell from
1.6754 s to 1.6508 s across the two sessions. The NAS median rose from
1.6602 s to 1.6683 s. The new Mech median was 0.57% below the earlier
NAS median and 1.05% below the concurrent NAS median. The means are
closer to a tie. Including the two slow Mech observations of 1.802 s
and 1.882 s, Mech took 0.35% less time than the concurrent NAS mean
and 0.26% more than the earlier NAS mean.

## Standard two-call comparison

This table compares the [previous compiler](../apple-m1-overlapping-reads/README.md)
with [two new calls](grid-mech.json) per implementation and class. Each
Mech call starts with a fresh heap. NAS initializes its fields before its
timed region.

| Class | Grid | Cycles | Previous Mech (s) | Current Mech (s) | Mech speedup | NAS (s) | NAS speed vs. Mech |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 256³ | 4 | 0.378 | 0.372 | 1.01× | 0.381 | 0.98× |
| B | 256³ | 20 | 1.676 | 1.648 | 1.02× | 1.665 | 0.99× |
| C | 512³ | 20 | 15.752 | 15.917 | 0.99× | 25.020 | 0.64× |

The two C calls took 16.142 s and 15.693 s for Mech and 25.859 s and 24.181 s for NAS.
In the [previous two-call comparison](../apple-m1-overlapping-reads/grid-mech.json),
NAS averaged 22.784 s and Mech averaged 15.752 s. The change from 0.69×
to 0.64× comes entirely from the slower NAS control. Mech itself took
0.165 s longer. Both NAS calls here took longer than any NAS call in
either six-run comparison.

## Memory activity during C

During the six comparisons in both orders, a separate observer polled
`ps` about every three seconds. While a Class C process was running it
recorded the process's resident size and the machine's `vm_stat` counters.
The [observations](memory.json) span the first to the last poll for each
process. They can include setup and omit part of the timed solve.
The rates below divide summed page counts by the total time observed
for that solver and use the machine's 16 KiB pages.

| Solver running | Observed seconds | Largest sampled resident size (MiB) | Compression (GiB/s) | Decompression (GiB/s) | Pages swapped out |
|---|---:|---:|---:|---:|---:|
| Mech | 73.0 | 2,859 | 0.158 | 0.214 | 0 |
| NAS | 113.0 | 3,411 | 1.012 | 1.014 | 0 |

Compression and decompression are system-wide counts. A page can count
many times. In the NAS source, `mg_data.f90` allocates two fields with
155,501,232 doubles each and another with 135,796,744 doubles for C.
Those three arrays alone total 3.33 GiB. These rates describe the
pressure on this 8 GiB machine.
They cannot isolate time lost by either solver or predict the ratio on
a machine with more RAM. The observer started after the two-call NAS
runs, so it cannot identify the cause of either individual time.

## What changed

### Carrying rounded values between expansions

The [compiler report](codegen.json) records an `expansion_chain` from
loop 1226 to loop 1278. Each loop doubles one dimension. In MultiGrid the
first doubles the number of rows, the second doubles the number of planes
and the final addition combines the correction with the old solution.

For each pair of columns, the compiler reads two neighboring rows from
two neighboring planes. On each plane it computes both output row phases
in source order. The two plane phases then consume these rounded values.
This produces eight outputs. The order of additions and multiplications
for each value stays unchanged. Each product and sum still rounds separately.

The first expansion on the fastest axis still runs separately. On each
finest-grid correction the combined passes omit an intermediate of
64 MiB on A and B or 512 MiB on C. The original consumer could read
a value more than once, so actual memory traffic can differ from the
size of the omitted array.

The optimization requires two compatible expansion maps, a single
consumer of the intermediate apart from its length, and a final
pointwise operation that can write into private storage. The compiler
checks the relationship between the two strides and periods, the exact
output lengths, the live inputs and the unobserved intermediate.
Rectangular shapes and other arithmetic expressions can qualify.
When any guard fails, the ordinary path remains available. If an output
is nonfinite the compiler discards the private result and retries the
ordinary maps to preserve NaN payload selection.

### Reusing large allocations

On macOS the scratch allocator keeps a bounded pool of whole mappings.
It still tries an unused exact match first. When the two largest mappings
have equal size, the allocator tries smaller mappings first for a partial
allocation. This leaves more space for two large outputs whose lifetimes
overlap. In the development trace for B, placing a 32 MiB temporary in
an idle 128 MiB mapping had forced another 128 MiB mapping to be acquired
while a 64 MiB mapping was idle. The new placement avoided that request.
The maximum live numeric payload is unchanged on all three classes.

A separate [Class B profile](diagnostics.json) sampled the worker every
millisecond. Residual and smoothing loops accounted for 849 of
1,138 samples (74.6%). Restriction accounted for 110.
The combined expansion now executes inside the main entry, which
accounted for 127 samples including other work. The 30 samples in
separate interpolation functions exclude that combined loop. All
profile data are separate from the timing tables.

## Separate process counters

Each [process measurement](diagnostics.json) is one additional call using
macOS `/usr/bin/time -l`. User and system time include input reading, heap
cleanup and process startup. The solver times above exclude these extra
runs.

| Class | Compiler | User (s) | System (s) | Page reclaims | Instructions (billions) |
|---|---|---:|---:|---:|---:|
| B | Previous | 1.66 | 0.04 | 36,559 | 29.66 |
| B | Current | 1.62 | 0.04 | 32,463 | 28.93 |
| C | Previous | 15.74 | 1.76 | 798,633 | 243.07 |
| C | Current | 13.92 | 1.70 | 799,117 | 236.96 |

The new Mech process retired 2.45% fewer instructions on B and 2.51%
fewer on C. Those counts compare Mech to itself and are independent
of the NAS time. The change in elapsed time also depends on memory
traffic and the cost of each instruction.

## Correctness and reproduction

NAS verified all calls. Each Mech residual matched the previous Mech
result bit for bit and agreed with NAS within the established relative
tolerance of 10⁻⁸. All six native objects from the original and decoded
programs had the same SHA-256 digest.
The [48 control cases](controls.json) cover asymmetric and mixed-scale
inputs at widths 4 through 128 and one, two, four or seven solver cycles.
Width 128 crosses both row and plane boundaries.

The compiler tests compare each output word and error location with
source-order execution. They use a different formula on rectangular
arrays, a single plane, odd dimensions, mismatched lengths, signed zero
and distinct NaN payloads. A live use of the intermediate or a different
wrap expression prevents the transformation. A separate allocator test
checks that a small temporary leaves space for both large buffers.

Use the [pinned toolchains](../apple-m1-baselines/README.md#reproduction)
and Mech revision `3e061f9be2ab99f7bbaa88915793fa794ce4a008`.
The previous compiler was `0e9eb95f237a86abd9658a1b1659e553af923d2c`.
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
python3 multigrid_report.py "$work" --baseline results/apple-m1-overlapping-reads
python3 multigrid_controls.py --include-128 "$previous/multigrid/A/worker" "$work/multigrid/A/worker"
python3 multigrid_order_check.py --pair-c --c-pairs 3 "$previous" "$work"
python3 multigrid_order_check.py --head-to-head B --pairs 12 "$previous" "$work"
for root in "$previous" "$work"
do
  /usr/bin/time -l "$root/multigrid/B/worker" 256 20 1 < "$work/multigrid/B/rhs.bin"
  /usr/bin/time -l "$root/multigrid/C/worker" 512 20 1 < "$work/multigrid/C/rhs.bin"
done
python3 multigrid_order_check.py --three-way C --vm-stat "$previous" "$work"
```

Omit `--vm-stat` to record only times in the three-way comparison.
Check the archived table with
`python3 multigrid_report.py results/apple-m1-fused-expansions --baseline results/apple-m1-overlapping-reads`.
