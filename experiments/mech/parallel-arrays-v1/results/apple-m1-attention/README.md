# One FP32 attention program on three Apple M1 targets

The [Draft 16 attention measurements](../apple-m1-attention-draft16/README.md)
cover the same FP32 source with the new range checks on both CPU teams and
the GPU. The measurements below use their original compiler revisions.

[Mech source](../../attention-f32.mec) · [Ratios and intervals](ratios.csv) · [One worker](cpu-1.json) · [Four workers](cpu-4.json) · [Reversed order](cpu-4-repeat.json) · [Metal](../apple-m1-metal/README.md) · [Compiler checks](controls.json)

Mech had the lower mean for **all 12 combinations** of four study inputs
and three targets. It also had the lower mean on all 12 matching controls
with mixed inputs. The closest comparison was the four-worker run with
16,384 × 64 mixed inputs. C took 1.028× as long.

**Mech is 1.000× in each column.** Each number divides the native mean
elapsed time by the Mech mean on the same target, input and worker count.
For example, 1.050× means the native implementation took 5% longer.
The geometric means weight the four shapes equally. The columns compare
implementations within a target. They do not measure CPU versus GPU speed.

## Study inputs

All entries of all three input matrices are one.

| Shape | Mech | Native CPU, 1 worker | Native CPU, 4 workers | Native GPU |
|---|---:|---:|---:|---:|
| 16,384 × 64 | 1.000× | 1.082× | 1.034× | 1.393× |
| 32,768 × 64 | 1.000× | 1.084× | 1.040× | 1.398× |
| 16,384 × 128 | 1.000× | 1.128× | 1.097× | 1.645× |
| 8,192 × 128 | 1.000× | 1.107× | 1.071× | 1.626× |
| Geometric mean | 1.000× | 1.100× | 1.060× | 1.511× |

## Mixed inputs

A deterministic byte stream (seed 42) supplies different slices for Q, K
and V. Each entry is `(byte - 128) / 512`, exactly representable in FP32.
Both distributions use the same compiled code for each shape and target.

| Shape | Mech | Native CPU, 1 worker | Native CPU, 4 workers | Native GPU |
|---|---:|---:|---:|---:|
| 16,384 × 64 | 1.000× | 1.071× | 1.028× | 1.391× |
| 32,768 × 64 | 1.000× | 1.096× | 1.054× | 1.400× |
| 16,384 × 128 | 1.000× | 1.128× | 1.098× | 1.635× |
| 8,192 × 128 | 1.000× | 1.101× | 1.072× | 1.613× |
| Geometric mean | 1.000× | 1.099× | 1.063× | 1.505× |

<details>
<summary>Mean milliseconds per call</summary>

Each pair is **Mech / native**. Lower is faster.

| Shape | Inputs | 1 CPU worker | 4 CPU workers | GPU |
|---|---|---:|---:|---:|
| 16,384 × 64 | uniform | 1,293.68 / 1,399.24 | 358.99 / 371.11 | 40.69 / 56.67 |
| 32,768 × 64 | uniform | 5,155.14 / 5,586.13 | 1,445.68 / 1,503.23 | 159.59 / 223.16 |
| 16,384 × 128 | uniform | 1,992.36 / 2,248.04 | 563.33 / 618.24 | 92.62 / 152.40 |
| 8,192 × 128 | uniform | 495.08 / 548.22 | 140.03 / 150.02 | 23.20 / 37.71 |
| 16,384 × 64 | mixed | 1,298.09 / 1,390.38 | 361.88 / 371.93 | 40.71 / 56.62 |
| 32,768 × 64 | mixed | 5,134.67 / 5,629.00 | 1,444.34 / 1,521.90 | 159.58 / 223.34 |
| 16,384 × 128 | mixed | 2,001.40 / 2,257.99 | 554.30 / 608.71 | 93.01 / 152.09 |
| 8,192 × 128 | mixed | 501.44 / 552.14 | 139.65 / 149.76 | 23.20 / 37.44 |

</details>

## How close was the multicore result?

The four-worker C control averaged **1.060×** as long across the four
study inputs and **1.063×** on the mixed controls by geometric mean.
Both series favored Mech on each case. C won three of the 68 individual
four-worker launch pairs. All eight pooled median comparisons and both
launch orders favored Mech. The closest interval starts at 1.007×, so
the smallest lead should be treated as machine-specific.

| Shape | Inputs | Native, first series | Native, repeat | Pooled 95% interval |
|---|---|---:|---:|---:|
| 16,384 × 64 | uniform | 1.025× | 1.042× | 1.017–1.051× |
| 16,384 × 64 | mixed | 1.039× | 1.016× | 1.007–1.049× |
| 32,768 × 64 | uniform | 1.049× | 1.031× | 1.018–1.062× |
| 32,768 × 64 | mixed | 1.043× | 1.064× | 1.016–1.092× |
| 16,384 × 128 | uniform | 1.075× | 1.109× | 1.056–1.139× |
| 16,384 × 128 | mixed | 1.095× | 1.101× | 1.087–1.109× |
| 8,192 × 128 | uniform | 1.058× | 1.085× | 1.047–1.096× |
| 8,192 × 128 | mixed | 1.081× | 1.064× | 1.055–1.089× |

The [CSV](ratios.csv) includes ratios of medians, ratios split by launch
order and two-sided 95% Fieller intervals for the ratios of means. Each CPU
pair contributes one mean per process, grouping the three calls that share
a warmup. Each GPU pair contributes one submission per program. Intervals
are descriptive for each case. Successive pairs can share thermal and
scheduling conditions, and there is no multiple-comparison adjustment.

## What ran

* **CPU** — Both worker counts use the same [tiled C control](../apple-m1-baselines/README.md#attention)
  from [CFAL](https://github.com/diku-dk/CFAL-bench/tree/a49156d464b06840331629d88385d4777203b6e0/FlashAttention/baseline-cpu).
  The port maps AVX2 intrinsics to NEON, preserves 128 × 128 blocking and
  uses GCC 16.1 with `-Ofast -mcpu=apple-m1` and OpenMP. We set the OpenMP
  thread count and limit to the Mech worker count and disabled dynamic teams.
  macOS scheduled the workers without affinity constraints. Both timers
  include the computation and its temporary storage. Mech also times packing
  and starting and joining the worker team. Loading and checking results,
  compilation and input transport are outside the timers.
* **GPU** — We reused the [measured GPU submissions](../apple-m1-metal/README.md)
  after reproducing the generated shader and dispatch plan hashes with
  the same Mech compiler binary. Mech generates the Metal kernels and
  schedules. Apple’s compiled MPSGraph attention operation is the independent
  control, with FP32 inputs, one head, unit scale and no mask. Both wall
  clocks cover encoding, submission and waiting with resident buffers.
  There were four warmups and 30 calls per implementation per case, with
  alternating order. The native runner printed `Failed to import MPS module`
  once per process. All command buffers completed with positive GPU
  timestamps and passed the numerical checks.

The [CPU runner](../../attention_teams.py) alternates which implementation
runs first in each pair of fresh processes. Each process warms up once and
times three calls. A series starts with four pairs and adds four at a time,
up to twelve pairs, only if either relative standard error reaches 3%.
We kept all calls in these series. Each implementation had 12 timed calls
on one worker and 24 on four workers per case, except for 36 on the
16,384 × 128 uniform four-worker case. The repeat there needed a second
batch after a relative standard error of 5.33%. The second four-worker series
reverses the initial order on every case. The table pools the two series.

## Checking that the program stays the same

[Mech 606f765846](https://github.com/mech-lang/mech/tree/606f765846a4b9d4d19c8822f3d947e867cadc46/hosts/gpu/src/array_aot)
compiled the unchanged [source](../../attention-f32.mec) for all three
targets. Its SHA-256 is `414be3e96b761f3b429a3ef07ca1a285b5984ebd1ae50675e005363c80f6941b`.
The CPU recognizes two matrix products with row-local maps and reductions
between them. Its product and transform objects match across worker counts.
The entry point divides work among workers. Metal checks when a common row
factor can move outside a product and when a change of maximum permits
rescaling all earlier exponential terms. These rules depend on the
expression, dimensions and supported arithmetic. They allow FP32 rounding
differences across targets. The timed compiler predates the changes below.

### What the optimizer recognizes

The timed CPU planner required a fixed sequence of row operations between
the products. That was a narrower optimization than the general matrix
product routines. It did not test the program name, the four benchmark
shapes or any input values. We removed that sequence requirement in the
[shared planner](https://github.com/mech-lang/mech/blob/d3f80fcfb1a747cf026663f1b3a861c3cffc24c3/hosts/gpu/src/array_aot/rows.rs).
The planner now derives each map and reduction from the graph. It accepts
zero, one or several operations. A reduction used for an in-place update
must consume the register being updated.

The [Metal pass](https://github.com/mech-lang/mech/blob/d3f80fcfb1a747cf026663f1b3a861c3cffc24c3/hosts/gpu/src/array_aot/metal/stream.rs)
tracks how a new tile can change previous contributions. Only a common
multiplier or no change can cross the linear accumulations. An unresolved
shift or a divisor without positive-sum evidence prevents the fusion.
The correctness argument assumes the finite, relaxed FP32 profile.

[Recompilation](generalized.json) reproduced all timed CPU objects, layouts
and runner source, plus the Metal shaders, dispatch plans and host source.
The compiler binary changed. We carried over the timings for the identical
generated code. No time is attributed to the act of compilation.


### Independent checks

The [untimed controls](../../attention_controls.py) rename the file and
every user-defined identifier. The CPU object bytes, Metal shader bytes
and kernel dispatches still match at all four sizes. The following
rectangular cases compare every output on both CPU worker counts and
Metal with a direct FP64 calculation.

* With matrices of 96 × 48, 160 × 48 and 160 × 32, the renamed program
  uses the streaming Metal kernel.
* Changing the dimensions to 97 × 49, 163 × 49 and 163 × 35 leaves partial
  tiles. Metal uses separate operations.
* Keeping the aligned dimensions and replacing maximum and exponential
  with minimum and square root also selects separate Metal operations.

For the timed inputs, Mech and C each reproduced their own
[archived output](../apple-m1-packed-rows/order.json) bit for bit on both
worker counts. The maximum absolute differences were 6.56 × 10⁻⁷ between
Mech and C and 6.38 × 10⁻⁸ between Mech CPU and Mech GPU. The acceptance
limit was 2 × 10⁻⁶. These local M1 results are separate from the paper's
EPYC and A30 measurements.

## Reproduction

From the experiment directory, recompute the tables and check the saved
measurements with Python 3.12 or newer.

```sh
python3 attention_portability.py
python3 -m unittest test_attention_teams
```

For a fresh run, follow the [Metal build and measurement steps](../apple-m1-metal/README.md#reproduction)
first. Keep `mech` and `out` from those steps. Use GCC 16.1 and set `cfal`
to the checkout of the CFAL revision linked above. Run on AC power with
no other jobs competing for the CPU or GPU. The CPU runner verifies the
new GPU reports against the same compiler binary before timing.

```sh
work="$(mktemp -d)/teams"
python3 attention_teams.py --mech "$mech" --cfal "$cfal" --work "$work" --gpu "$out"
python3 attention_teams.py --mech "$mech" --cfal "$cfal" --work "$work" --gpu "$out" --repeat-four
python3 attention_controls.py --mech "$mech" --work "$work" --gpu "$out"
python3 attention_portability.py --work "$work" --gpu "$out" --csv "$work/ratios.csv"
```

To compare a later compiler, build the same driver in a separate checkout
named by `candidate`. Use its original Git history so the check can also
retrieve the measured Metal host. This check rejects changed object code
or dispatch plans. A change requires fresh timings.

```sh
python3 attention_controls.py --mech "$candidate" --work "$work" --gpu "$out" \
  --compare-revision "$work/recompiled.json"
```
