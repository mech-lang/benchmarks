# MultiGrid with input and row reuse

The compiler can now read a repeated input block from one shared location
and keep a subrow alive without copying it. The [solver](../../multigrid-stencil.mec)
and [host](../../m1/baselines/grid_worker.rs) are unchanged. All measurements
used one CPU worker on an Apple M1 with 8 GiB of RAM and AC power.

## Sensitivity to run order

The [run order check](order.json) uses fresh processes. A and B cover all
six permutations of the previous compiler, the current compiler and NAS.
C covers both orders of current Mech and NAS. Times are arithmetic means of
calls inside the solver. A ratio of 1.00× in the last column means parity.

| Class | Previous Mech (s) | Current Mech (s) | NAS (s) | Mech speedup | NAS speed vs. Mech |
|---|---:|---:|---:|---:|---:|
| A | 0.453 | 0.421 | 0.383 | 1.08× | 1.10× |
| B | 2.079 | 1.910 | 1.673 | 1.09× | 1.14× |
| C | — | 18.292 | 15.673 | — | 1.17× |

For C, running Mech first gave 18.218 s for Mech and 16.590 s for NAS.
Running NAS first gave 18.366 s for Mech and 14.756 s for NAS.
These samples are sensitive to memory pressure. Both the compiler's
working data and the 1 GiB input have to fit alongside other processes.

## Standard two-call comparison

This table uses the [previous archived results](../apple-m1-partial-sums/README.md)
and [two new calls](grid-mech.json) per implementation and class.
The host starts a fresh heap for each Mech call. NAS initializes its fields
before its timed region. These timing boundaries follow the established
comparison.

| Class | Grid | Cycles | Previous Mech (s) | Current Mech (s) | Mech speedup | NAS (s) | NAS speed vs. Mech |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 256³ | 4 | 0.452 | 0.425 | 1.06× | 0.383 | 1.11× |
| B | 256³ | 20 | 2.084 | 1.913 | 1.09× | 1.677 | 1.14× |
| C | 512³ | 20 | 27.336 | 17.987 | 1.52× | 15.907 | 1.13× |

The two C measurements were 17.890 s and 18.084 s for Mech and 18.010 s and 13.805 s for NAS.

## Why reuse helped

The compiler selected two maps that read the same unmodified input at the
current cell. It compares newly reached 128 KiB blocks to the first one
using integer vector operations. For a complete row inside a matching
block it redirects the read. The original arithmetic still runs in the same
order. A single differing bit leaves the whole block on its original
storage. A partial trailing block or a row crossing a boundary keeps its
original address too.

An [independent count of the input bytes](blocks.json) found 1,003
repeats of the first block out of 1,024 total blocks on A and B. C had
8,171 repeats out of 8,192. Each input therefore needs only 21 distinct
block locations for these later reads. The first comparison still needs
to visit the input. Dense data with distinct blocks will see much less
benefit from this path. The directory takes 8,200 bytes in the entry frame.

The [compiler report](codegen.json) also identifies a recurring row
concatenation and two subrow selections. The solver holds residuals from
multiple levels in a flat row. The generated program can prepend a smaller
row using private space at the front. On the way back up, selecting the
prefix and remainder can retain their owner. Shared storage stays intact
while either view is live. These changes reduce copies. Peak live numeric
payload remains 320 MiB on A and B and 2.5 GiB on C, plus 24 bytes in each
case, excluding the host input.

## Separate process counters

We ran one additional call for each [process measurement](diagnostics.json)
using macOS `/usr/bin/time -l`. User and system time include input reading,
heap cleanup and process startup. The solver times above exclude this
extra diagnostic run.

| Class | Compiler | User (s) | System (s) | Page reclaims | Instructions (billions) |
|---|---|---:|---:|---:|---:|
| B | Previous | 2.05 | 0.04 | 32,461 | 34.60 |
| B | Current | 1.86 | 0.04 | 36,549 | 33.22 |
| C | Previous | 18.99 | 10.27 | 4,705,066 | 326.48 |
| C | Current | 16.09 | 1.62 | 728,898 | 270.69 |

These measurements support reduced memory pressure on C. They do not
separate the cost of the input reads from all other memory accesses.
The program still writes intermediate arrays when shrinking and growing
the grids, and makes separate passes for the residual and smoothing.

## Remaining work

A separate Class B process was sampled at 1 ms intervals with macOS
`sample`. Of 1,347 samples, 642 were in residuals and 350 in smoothing
(73.6% combined). Interpolation accounted for 182 and restriction for
131. The counts group top-of-stack symbols reported at least five times
in the current worker. The profile shows how Mech spends time. Estimating
the difference from NAS requires measuring both implementations.

The largest three loops are the finest-grid residual, smoothing update
and subsequent residual. A compiler schedule that feeds one loop's rows
directly to the next would need to preserve periodic boundaries and
the original operands of in-place updates.

## Correctness and reproduction

All NAS calls passed verification. Each Mech residual matched the previous
Mech result bit for bit and agreed with NAS within relative tolerance
10⁻⁸. All six original and decoded objects had the same byte hash. The
[40 further controls](controls.json) compare final residuals on asymmetric
and mixed-scale inputs. Compiler tests also compare individual output
cells with scalar execution, including signed zeros, NaNs, and blocks
with a mismatch at the end. Separate tests keep overlapping views live
across prepends and check a source error.

Use the [pinned toolchains](../apple-m1-baselines/README.md#reproduction)
and Mech revision `0269b5524856f3f69da14527ffeaeaec00c1235c`.
The previous compiler was `f3d94da9558a829bea899f477c8213d99cbb40f9`.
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
python3 multigrid_report.py "$work" --baseline results/apple-m1-partial-sums
python3 multigrid_controls.py "$previous/multigrid/A/worker" "$work/multigrid/A/worker"
python3 multigrid_order_check.py --pair-c "$previous" "$work"
for root in "$previous" "$work"
do
  /usr/bin/time -l "$root/multigrid/B/worker" 256 20 1 < "$work/multigrid/B/rhs.bin"
  /usr/bin/time -l "$root/multigrid/C/worker" 512 20 1 < "$work/multigrid/C/rhs.bin"
done
"$work/multigrid/B/worker" 256 20 1 < "$work/multigrid/B/rhs.bin" &
pid=$!
sample "$pid" 2 1 -file "$work/sample-B.txt"
wait "$pid"
```

Check the archived table with
`python3 multigrid_report.py results/apple-m1-row-reuse --baseline results/apple-m1-partial-sums`.
