# Checked FP32 attention on Apple M1

[Mech source](../../attention-f32.mec) · [Ratios and intervals](ratios.csv) · [One worker](cpu-1.json) · [Four workers](cpu-4.json) · [Repeat](cpu-4-repeat.json) · [Uniform GPU](attention-full-uniform.json) · [Mixed GPU](attention-full-mixed.json)

We compiled the same Mech comprehension for all three targets using
[Mech 0503476df1](https://github.com/mech-lang/mech/tree/0503476df140db809312a8db4015a4bb8819a5e0/hosts/gpu/src/array_aot).
Mech had the lower mean in **12 of 12** comparisons on the study
inputs and **12 of 12** on mixed inputs. The smallest ratio was
**1.042×** for 16,384 × 64 mixed on four CPU workers. Individual 95% intervals include parity for 16,384 × 64 uniform on one CPU worker and 32,768 × 64 mixed on four CPU workers.

**Each ratio is native elapsed time divided by Mech elapsed time** at
the same shape, input and worker count. A ratio of 1.05× means the native
implementation took 5% longer. The geometric mean gives each shape the same
weight. These results describe this M1 and its software stack. The paper
used different hardware.

## Study inputs

All three input matrices contain ones.

| Shape | Mech | Native CPU, 1 worker | Native CPU, 4 workers | Native GPU |
|---|---:|---:|---:|---:|
| 16,384 × 64 | 1.000× | 1.051× | 1.046× | 1.352× |
| 32,768 × 64 | 1.000× | 1.081× | 1.055× | 1.373× |
| 16,384 × 128 | 1.000× | 1.129× | 1.092× | 1.619× |
| 8,192 × 128 | 1.000× | 1.105× | 1.065× | 1.604× |
| Geometric mean | 1.000× | 1.091× | 1.064× | 1.482× |

## Mixed inputs

The [input generator](../../attention_order_check.py) uses seed 42 and
separate, exactly representable FP32 values for each matrix. This exercises
a changing maximum and nonuniform weights.

| Shape | Mech | Native CPU, 1 worker | Native CPU, 4 workers | Native GPU |
|---|---:|---:|---:|---:|
| 16,384 × 64 | 1.000× | 1.076× | 1.042× | 1.360× |
| 32,768 × 64 | 1.000× | 1.083× | 1.048× | 1.371× |
| 16,384 × 128 | 1.000× | 1.131× | 1.074× | 1.632× |
| 8,192 × 128 | 1.000× | 1.100× | 1.072× | 1.604× |
| Geometric mean | 1.000× | 1.097× | 1.059× | 1.486× |

## What the compiler can prove

The [shared graph](https://github.com/mech-lang/mech/blob/0503476df140db809312a8db4015a4bb8819a5e0/hosts/gpu/src/array_aot/rows.rs)
follows data dependencies and typed shapes. It can lower zero or more maps
and reductions between products. The row being updated and the operand of
an in-place reduction must be the same value. Names and particular matrix
sizes cannot establish that property.

[Draft 16 signature specialization](https://github.com/mech-lang/mech/blob/0503476df140db809312a8db4015a4bb8819a5e0/hosts/gpu/src/array_aot/grid.rs)
solves for the common contraction axis and integer tile counts, and checks
that the inferred types reconstruct both arguments. Tails can still use a
scalar CPU row or separate Metal operations. The compiler reads Mech's
canonical source artifact. The separate Draft 16 module parser cannot yet
read the selection expression in this source.

[Range analysis](https://github.com/mech-lang/mech/blob/0503476df140db809312a8db4015a4bb8819a5e0/hosts/gpu/src/array_aot/bounds.rs)
propagates absolute bounds through the row operations. The compiler also
tracks a selected extremum through subtraction. A maximum shift produces
a nonpositive row containing a zero. Exponentiation then gives terms in
[0, 1], including a one. This proves the denominator is at least one.

The input bound is checked on every invocation. Failure selects the checked
version. Both versions test the final contraction because its right operand
has no such bound. The CPU scan, device scan and completion checks all count
toward the times below. The Metal schedule permits FP32 reassociation,
multiply-add contraction and fast transcendental operations, so the proof
of a safe range does not establish bitwise equivalence to strict IEEE math.

### What checking each score cost

The [preceding revision](https://github.com/mech-lang/mech/commit/f6aeca7e2e80e6c81df41e419ecb373073ef5794)
checked the intermediate values directly. We retained its [uniform](per-operation/attention-full-uniform.json)
and [mixed](per-operation/attention-full-mixed.json) GPU runs, including
the width-64 losses. The first two columns below each use the MPSGraph
time from their own run. The last column compares Mech's own elapsed times
directly. A value above one there means the input bound saved time.
Every output hash matched between builds. These were successive runs,
so differences include any changes in machine load.

| Shape | Inputs | MPSGraph / per-operation | MPSGraph / bounded | Per-operation / bounded |
|---|---|---:|---:|---:|
| 16,384 × 64 | uniform | 0.975× | 1.352× | 1.394× |
| 32,768 × 64 | uniform | 0.975× | 1.373× | 1.407× |
| 16,384 × 128 | uniform | 1.441× | 1.619× | 1.121× |
| 8,192 × 128 | uniform | 1.429× | 1.604× | 1.116× |
| 16,384 × 64 | mixed | 0.974× | 1.360× | 1.397× |
| 32,768 × 64 | mixed | 0.979× | 1.371× | 1.403× |
| 16,384 × 128 | mixed | 1.402× | 1.632× | 1.127× |
| 8,192 × 128 | mixed | 1.435× | 1.604× | 1.109× |

## CPU repeats and timing variation

| Shape | Inputs | Native, first series | Native, repeat | Pooled 95% interval |
|---|---|---:|---:|---:|
| 16,384 × 64 | uniform | 1.045× | 1.047× | 1.037–1.055× |
| 16,384 × 64 | mixed | 1.042× | 1.043× | 1.029–1.056× |
| 32,768 × 64 | uniform | 1.056× | 1.052× | 1.017–1.093× |
| 32,768 × 64 | mixed | 1.055× | 1.034× | 0.993–1.107× |
| 16,384 × 128 | uniform | 1.084× | 1.101× | 1.074–1.112× |
| 16,384 × 128 | mixed | 1.072× | 1.077× | 1.061–1.088× |
| 8,192 × 128 | uniform | 1.059× | 1.071× | 1.055–1.076× |
| 8,192 × 128 | mixed | 1.076× | 1.068× | 1.053–1.091× |

The [CPU runner](../../attention_teams.py) alternates which program runs
first in each pair of fresh processes. Each process performs one warmup and
three timed calls. It collects four pairs initially. When either relative
standard error reaches 3%, it appends four pairs at a time up to twelve,
regardless of the winner. A second four-worker run reverses the starting
order at each shape. The main tables pool both runs, keeping every sample.

Here are all checkpoints for series that needed additional samples.
Each line includes the preceding calls in the same series.

| Workers | Series | Shape | Inputs | Calls | Native / Mech | Larger relative SE |
|---:|---|---|---|---:|---:|---:|
| 4 | First | 32,768 × 64 | uniform | 12 | 1.087× | 3.84% |
| 4 | First | 32,768 × 64 | uniform | 24 | 1.056× | 1.98% |
| 4 | First | 32,768 × 64 | mixed | 12 | 0.994× | 4.56% |
| 4 | First | 32,768 × 64 | mixed | 24 | 1.055× | 2.45% |

The CSV gives the ratio of medians, both launch orders and descriptive
two-sided 95% Fieller intervals for the ratio of means. A CPU observation
is one process mean, a GPU observation one submission. Pairs on a single
machine can share temperature and scheduling effects. We made no adjustment
for multiple comparisons.

<details>
<summary>Mean milliseconds per call, Mech / native</summary>

| Shape | Inputs | 1 CPU worker | 4 CPU workers | GPU |
|---|---|---:|---:|---:|
| 16,384 × 64 | uniform | 1,334.03 / 1,402.23 | 354.68 / 370.90 | 41.67 / 56.35 |
| 32,768 × 64 | uniform | 5,253.09 / 5,677.48 | 1,445.04 / 1,524.24 | 162.69 / 223.44 |
| 16,384 × 128 | uniform | 2,002.27 / 2,259.83 | 555.69 / 607.04 | 93.86 / 151.98 |
| 8,192 × 128 | uniform | 499.83 / 552.54 | 139.26 / 148.35 | 23.64 / 37.92 |
| 16,384 × 64 | mixed | 1,299.03 / 1,397.45 | 357.41 / 372.55 | 41.67 / 56.66 |
| 32,768 × 64 | mixed | 5,148.67 / 5,573.46 | 1,466.73 / 1,537.19 | 162.73 / 223.12 |
| 16,384 × 128 | mixed | 1,999.99 / 2,261.58 | 566.21 / 608.26 | 93.70 / 152.93 |
| 8,192 × 128 | mixed | 505.26 / 555.57 | 139.31 / 149.32 | 23.53 / 37.76 |

</details>

## Validation and timing boundaries

* Both CPU columns compare with the same [tiled C implementation](../apple-m1-baselines/README.md#attention)
  from [CFAL](https://github.com/diku-dk/CFAL-bench/tree/a49156d464b06840331629d88385d4777203b6e0/FlashAttention/baseline-cpu).
  Its AVX2 intrinsics were ported to NEON. It retains 128 × 128 blocking,
  GCC 16.1, `-Ofast -mcpu=apple-m1` and OpenMP. Its thread count and limit
  match the Mech team, with dynamic teams off. Timers include temporary
  storage, packing, team creation and execution. Input transport, compilation
  and reference comparisons occur outside the CPU timers.
* Mech emits its own Metal shaders and dispatches. The independent native
  comparison is Apple's compiled unmasked MPSGraph operation, one head and
  unit scale. Both use resident buffers and alternate order. Each mean
  covers 30 submissions after four warmups, timed from encoding through
  completion. The native runner printed `Failed to import MPS module`.
  All submissions completed with positive GPU timestamps and passed the
  numerical checks. We cannot infer Apple's internal kernel choice from
  these measurements.
* On both worker counts Mech and C each reproduced their own
  [archived outputs](../apple-m1-packed-rows/order.json) bit for bit.
  Maximum absolute errors were 6.56e-07 for Mech CPU versus C and
  7.08e-08 across the CPU and GPU cross-checks. The limit was 2e-6.
* [Untimed controls](controls.json) rename the program and every identifier.
  CPU objects, shaders and launch plans still match. Three unrelated
  rectangular shapes or expressions exercise full tiles, tails and a
  minimum with square root. Each output is compared with an independent
  FP64 calculation. The [recompilation check](recompiled.json) verifies
  that [Mech ce865fe0c5](https://github.com/mech-lang/mech/commit/ce865fe0c5e6c1fee6ca24d45dde6a3cf64e7910)
  still emits the measured objects and Metal plans and uses the same hosts.

## Reproduction

From this experiment directory with Python 3.12 or newer, verify the
archived samples and recompute all tables.

```sh
data=results/apple-m1-attention-draft16
python3 attention_portability.py --work "$data" --gpu "$data" --bounds
python3 -m unittest test_attention_teams
```

For fresh measurements, use an Apple M1 on AC power. Set `mech` to the
absolute path of Mech at `0503476df140db809312a8db4015a4bb8819a5e0` and `cfal`
to the CFAL revision above. The CPU runner creates its own results folder
and checks the GPU compiler and source hashes before collecting samples.

```sh
out="$(mktemp -d)"
(cd "$mech" && cargo build --locked --release -p mech-gpu --no-default-features \
  --features canonical-native-program --example fused_qualification \
  --config 'profile.release.package.mech-gpu.opt-level=0' \
  --config 'profile.release.package.mech-gpu.codegen-units=256' -j 3)
driver="$mech/target/release/examples/fused_qualification"
swiftc -O "$mech/hosts/gpu/src/array_aot/metal/MetalArray.swift" \
  m1/gpu/main.swift m1/gpu/Native.swift -o "$out/compare"
python3 m1_gpu.py --driver "$driver" --runner "$out/compare" --work "$out" --full --samples 30
python3 m1_gpu.py --driver "$driver" --runner "$out/compare" --work "$out" --full --samples 30 --mixed
work="$out/teams"
python3 attention_teams.py --mech "$mech" --cfal "$cfal" --work "$work" --gpu "$out"
python3 attention_teams.py --mech "$mech" --cfal "$cfal" --work "$work" --gpu "$out" --repeat-four
python3 attention_controls.py --mech "$mech" --work "$work" --gpu "$out"
python3 attention_portability.py --work "$work" --gpu "$out" --csv "$work/ratios.csv"
```

To reproduce the per-operation GPU control, repeat the build, Swift
compilation and both GPU runs with the preceding revision in a different
directory. Place those two reports in `$out/per-operation` and add
`--bounds` to the final command. The [earlier study](../apple-m1-attention/README.md)
records the pre-Draft 16 compiler separately.
