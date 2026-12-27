# FP32 Attention with packed rows between products

On one Apple M1 worker, the new Mech compiler took **0.883–0.937×**
the time used by the tiled C implementation across the four full study
sizes. Mech ran **1.492–1.675×** as fast as the previous compiler in the
same session. Both compilers returned the same bits for every output
on all four study inputs and four additional nonuniform inputs.

[Mech source](../../attention-f32.mec) · [C port and settings](../apple-m1-baselines/README.md#attention) · [Run orders and calls](order.json) · [Report generator](../../attention_report.py)

## Direct comparison

We rotated the old compiler's executable, the new compiler's executable
and C through all three starting positions for each input. Each program
ran alone in a fresh process with one warmup and two timed calls per
position. Times are means of all six calls per implementation. **New / C**
divides the new Mech mean by the C mean. Below 1.000× is faster for Mech.
The median column divides the two medians. Mech speedup divides the old
Mech mean by the new one, independent of the C time.

For each of the eight inputs, the slowest new Mech call took less time
than the fastest C call on that input. Even with the earlier C means
held fixed, the new Mech means on the four study inputs were between
0.874× and 0.932× the C times.

### Study inputs

All entries of Q, K and V are one in the archived study. Both Mech
versions returned exactly one at every position.

| Shape | Old Mech (s) | New Mech (s) | C (s) | New / C | Median ratio | Mech speedup | Max error vs C |
|---|---:|---:|---:|---:|---:|---:|---:|
| 16,384 × 64 | 2.1273 | 1.2773 | 1.3631 | 0.937× | 0.938× | 1.665× | 5.96e-07 |
| 32,768 × 64 | 8.5589 | 5.1089 | 5.5567 | 0.919× | 0.920× | 1.675× | 6.56e-07 |
| 16,384 × 128 | 2.9599 | 1.9842 | 2.2476 | 0.883× | 0.883× | 1.492× | 5.96e-07 |
| 8,192 × 128 | 0.7410 | 0.4962 | 0.5480 | 0.906× | 0.906× | 1.493× | 1.79e-07 |

### Mixed inputs at the same sizes

We rotated the programs in reverse order and varied all three matrices.
For each shape, Python's `Random(42).randbytes(3*n*d)` supplies
three consecutive arrays of bytes. Each value `(byte - 128) / 512` is
exact in FP32. C reads the exact decimal representations using its
`-io` mode. Mech reads the corresponding FP32 bits. Both use the same
compiled code as for the study inputs.

| Shape | Old Mech (s) | New Mech (s) | C (s) | New / C | Median ratio | Mech speedup | Max error vs C |
|---|---:|---:|---:|---:|---:|---:|---:|
| 16,384 × 64 | 2.1268 | 1.2812 | 1.3686 | 0.936× | 0.942× | 1.660× | 4.52e-08 |
| 32,768 × 64 | 8.4988 | 5.1151 | 5.5549 | 0.921× | 0.920× | 1.662× | 6.12e-08 |
| 16,384 × 128 | 2.9537 | 1.9994 | 2.2517 | 0.888× | 0.888× | 1.477× | 6.52e-08 |
| 8,192 × 128 | 0.7423 | 0.4969 | 0.5498 | 0.904× | 0.907× | 1.494× | 4.56e-08 |

The [runner](../../attention_order_check.py) checks every returned value
for finiteness and enforces an absolute error limit of 2 × 10⁻⁶ between
Mech and C. C uses an online softmax with 128 × 128 blocks. Mech subtracts
each row maximum before computing the weights. The two programs can
round differently. The runner also requires byte equality across Mech
builds, repeated calls and run orders. C results must repeat exactly.

## Effect of the control time

The [standard two-call run](attention.json) used the same C executable
as the [earlier M1 comparison](../apple-m1-baselines/attention.json).
Its first C call at 16,384 × 64 took 1.7964 s, versus 1.3655 s for the
second. That raises the C mean and makes the 0.808× ratio look unusually
favorable. We kept both calls. The last two columns hold the earlier C
mean fixed for the new two-call and rotated Mech results respectively.

| Shape | New Mech (s) | Fresh C (s) | New / fresh C | Earlier C (s) | New / earlier C | Rotated Mech / earlier C |
|---|---:|---:|---:|---:|---:|---:|
| 16,384 × 64 | 1.2772 | 1.5810 | 0.808× | 1.3701 | 0.932× | 0.932× |
| 32,768 × 64 | 5.1094 | 5.5376 | 0.923× | 5.6004 | 0.912× | 0.912× |
| 16,384 × 128 | 1.9894 | 2.2497 | 0.884× | 2.2707 | 0.876× | 0.874× |
| 8,192 × 128 | 0.5004 | 0.5582 | 0.897× | 0.5479 | 0.913× | 0.906× |

## What changed

The [instruction counts and profiles](codegen.json) cover 16,384 × 64.
In the earlier build, scalar selection, ordered sum and final division
accounted for 1,220 of 2,912 samples on the uniform input and 1,124 of
2,917 on mixed data. We used macOS `sample` separately from the timed
comparisons, requesting four seconds at 1 ms intervals during a worker
run including warmup. These counts help locate work and are approximate.

* The compiler already generated an 8 × 8 product tile. On little-endian
  AArch64 it now loads four adjacent right-hand values together and uses
  each lane directly. In each product loop, `otool -tv` shows four vector
  loads in place of two vector and eight scalar loads. Both loops keep
  16 `fmla.4s` instructions in the same accumulation order.
* When the first product has complete tiles, its result already has the
  layout needed by the second. The compiler keeps eight independent rows
  side by side through selection, arithmetic and the ordered sum. Each
  vector lane visits a single row in source order. The existing scalar
  math path still calls `expf`. This removes a temporary of eight FP32
  rows, saving 256 KiB to 1 MiB per worker on these shapes.
* The decision uses the typed operations and extents. It never inspects
  input values. Incomplete first-product tiles keep the scalar row path.
  Compiler tests compare these paths bit for bit on rectangular products,
  four predicates, four unary functions and multiple workers.

## Reproduction

Run `python3 attention_report.py` from the experiment directory to check
the archived comparison and regenerate the three tables. The tests
also check input hashes, instruction counts and scratch sizes.

To repeat the measurements, use the same Apple M1 system on AC power
with GCC 16.1, the macOS SDK, Python 3.12 or later and Rust. Set
`old_mech` and `mech` to clean Mech checkouts at
`59b24d1d0f031ea77d1719135ec37e90e4adf275` and
`97b4da4b4ff89d124a77c03bf68de4163f093f3d`, and `cfal` to CFAL-bench
at `a49156d464b06840331629d88385d4777203b6e0`. Run from this experiment's
top-level directory.

```sh
for tree in "$old_mech" "$mech"
do
  (cd "$tree" && cargo build --locked --release -p mech-gpu --no-default-features \
    --features canonical-native-program --example fused_qualification)
done
work=$(mktemp -d)
python3 baseline_cpu.py --mech "$mech" --cfal "$cfal" --work "$work" --kernel attention --samples 2
python3 attention_order_check.py "$work" "$old_mech/target/release/examples/fused_qualification" \
  "$mech/target/release/examples/fused_qualification"
python3 attention_report.py "$work"
python3 -m unittest -q test_attention
```

Both builds use the unchanged array timing host. The Mech timer includes
output and scratch allocation, packing and all generated computation.
Compilation, linking, input transport and result checks are outside timing.
The comparison checks host and toolchain metadata, the C executable hash
and the generated objects for each Mech build. Changes to these can
prevent a direct comparison with this archive.
