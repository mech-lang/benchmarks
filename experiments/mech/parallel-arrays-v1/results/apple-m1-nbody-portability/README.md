# One N-body program on the M1 CPU and GPU

The [same 19 lines of Mech](../../nbody-openmp.mec) ran all three full
trajectories on one CPU worker, four CPU workers and the Apple M1 GPU.
Every final position matched the strict OpenMP C reference bit for
bit. The source, initial conditions and integration rule are
identical across targets. Counted lines exclude blank lines and comments.

[Checked ratios](ratios.csv) · [One CPU worker, archived](../apple-m1-full-draft16/nbody.json) · [Four CPU workers](cpu.json) · [Metal 1k](1000/gpu.json) · [Metal 10k](10000/gpu.json) · [Metal 100k](100000/gpu.json) · [Compiler output hashes](recompiled.json)

The [completed N-body comparison](../apple-m1-validation/README.md#n-body-repeats)
includes the initial pairs below and the later launches in both orders.
It reports timing precision and intervals for each CPU and GPU size.

## Results

Each cell divides the comparison program's time by Mech's time **on
the same target**. Mech is 1.000×. Higher values favor Mech.

| Bodies | Steps | Strict C, one worker | Strict C, four workers | Handwritten Metal |
|---:|---:|---:|---:|---:|
| 1,000 | 100,000 | 1.941× | 1.831× | 1.505× |
| 10,000 | 1,000 | 1.984× | 1.876× | 1.764× |
| 100,000 | 10 | 1.954× | 1.908× | 1.640× |

These are local comparisons on a Mac mini with an 8 GB Apple M1 on AC
power. Each trajectory contains 100 billion ordered interactions.
GPU times include command encoding, synchronization and error checks.
The [CSV](ratios.csv) also gives device time alone. The GPU implements
double precision in software here. Mech on this GPU took
10.09–10.56× as long as Mech on four CPU workers.
The Metal comparison measures the two schedules with a shared arithmetic
library. It cannot establish performance relative to hardware FP64 or
the paper's NVIDIA A30.

### Which timings are new?

The four-worker launches ran serially in both orders, in fresh processes.
The table divides the two arithmetic means. The Mech CPU timer includes team
creation, recurrence and synchronization. The C timer covers the
original simulation loop with its OpenMP regions. The one-worker column
retains the single full calls from [the earlier run](../apple-m1-full-draft16/README.md).
The four-worker driver was already built when the Metal changes began.
Recompiling with Mech revision `142439479b`
reproduced the Cranelift object bytes, ABI and host source at each
worker count. The records retain the actual driver and build hashes.
A Rust host executable can also contain the temporary compilation path.

One fresh process ran each full Metal trajectory per implementation.
Mech went first at 100k and 1k, and the control went first at 10k.
Each timer starts after pipeline creation and buffer allocation. Both
include initialization and all steps. Data transport, loading the source,
compilation and result serialization are outside the timers. A single
pair at each size gives no estimate of timing variance. VM counters
cover the whole system.

## Arithmetic and schedules

The [CFAL OpenMP C program](https://github.com/diku-dk/CFAL-bench/blob/a49156d464b06840331629d88385d4777203b6e0/nbody-naive/baseline-cpu/nbody.c)
starts body *i* at (*i*, 2*i*, 3*i*), with zero velocity and unit mass.
The step is 0.01. It adds 2⁻⁵³ after the square root, divides by the
cube of that distance and updates position using the new velocity.
The [strict C build](../apple-m1-baselines/README.md#n-body) disables
contraction. Fast math changed the final positions in two earlier runs.
The separate [signed-mass source](../../nbody.mec) follows the Futhark
equation and has different inputs.

On both targets the compiler proves from the scalar expression graph
that exchanging two rows negates a contribution under checked bounds
and equal weights. The CPU schedule
uses SIMD and coordinates adjacent blocks across workers. On Metal,
the generated kernels in `hosts/gpu/src/fused_f64/tile/pairs.metal`
evaluate each unordered pair once. Blocks advance in order of the sum
of their indices, so every row receives contributions in source order.
Temporary term storage is limited to 128 MiB. Failure of a runtime
premise discards the private result and replays the original GPU fold.
The full launches checked that the paired schedule actually ran.

The local GPU control uses [handwritten Metal](../../m1/gpu/NBody.metal).
For larger arrays it assigns one thread to each destination and uses the
same command host as Mech. To keep more threads busy on small arrays
the [dense control](../../m1/gpu/NBodyDense.metal) evaluates all directed
interactions in parallel and then sums each component in order. Its
[host](../../m1/gpu/NBodyDense.swift) uses the same timing boundary.
This schedule is selected whenever all terms fit in 128 MiB, here at
1,000 bodies. Neither control uses the compiler's exchange proof.

Both Metal implementations share the binary64 primitives in
`hosts/gpu/src/array_aot/metal/binary64.metal`.
FP32 estimates propose division and square root digits. Integer products
and remainders establish the correct rounding before use. A failed
estimate triggers the original integer algorithm. Every full launch
must match the independently computed strict C position hash. The
[eight smaller controls](controls.json) include nonuniform weights and
both Mech formulations. They compare CPU and GPU output bytes.

## Reproduction

The timed Metal compiler was `142439479bb3a8db02a8f850560ae207bd2d0703`
in `mech-lang/mech`. The follow-up test revision `b9375f106e` checked
639,700 binary64 results across all normal exponent fields with zero
mismatches.

Use the [pinned CFAL sources and instrumented C build](../apple-m1-baselines/README.md#reproduction)
and [release driver settings](../apple-m1-full-draft16/README.md#reproduction).
Set `mech` to the absolute compiler checkout and `native` to the directory
containing the pinned `strict` executable. The scripts check the executable
hash and record the measured revisions. Use a fresh output directory
for each experiment. Run from `experiments/mech/parallel-arrays-v1`.

```sh
out=$(mktemp -d)
driver="$mech/target/release/examples/fused_qualification"
python3 "$mech/scripts/test-metal-stream.py" "$driver"
swift "$mech/scripts/test-metal-binary64.swift" "$mech/hosts/gpu/src/array_aot/metal/binary64.metal"
python3 nbody_portability.py cpu --mech "$mech" --native "$native" --work "$out"
python3 nbody_portability.py gpu --mech "$mech" --work "$out"
python3 metal_stream_check.py --mech "$mech" --output "$out/controls.json"
python3 nbody_portability_report.py "$out" --recompile "$mech" > "$out/ratios.csv"
python3 -m unittest -q test_nbody_portability
```

The final command checks the archived records. The report command
validates the new run and compares the generated CPU objects and Metal
shaders with the timed versions. To verify an existing archive, pass its
directory to the report command with `--recompile`. This preserves the
original build record. Keep the CPU and GPU launches separate.
