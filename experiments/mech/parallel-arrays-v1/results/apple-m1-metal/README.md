# Attention on the Apple M1 GPU

The [Draft 16 attention measurements](../apple-m1-attention-draft16/README.md)
cover the same FP32 source with the new range checks on both CPU teams and
the GPU. The measurements below use their original compiler revisions.

The CPU and GPU compilers read the same [Mech program](../../attention-f32.mec).
The runner verifies its hash against the earlier CPU study. Mech emits a
single Metal compute kernel for each full input. Apple's MPSGraph runs
only the independent [native baseline](../../m1/gpu/Native.swift).

The [three-target comparison](../apple-m1-attention/README.md) pairs
these results with the one-worker and four-worker C comparisons.

## Relative elapsed time

Mech is 1.000×. Each other entry is the native mean divided by the Mech
mean, so values above one favor Mech. Wall time includes creating a
command buffer, encoding, submitting and waiting for completion. The last
two columns use the Metal GPU timestamps for the same submissions.

| Rows × width | Mech | Native, uniform | Native, mixed | Native GPU only, uniform | Native GPU only, mixed |
|---|---:|---:|---:|---:|---:|
| 16,384 × 64 | 1.000× | 1.393× | 1.391× | 1.389× | 1.390× |
| 32,768 × 64 | 1.000× | 1.398× | 1.400× | 1.398× | 1.399× |
| 16,384 × 128 | 1.000× | 1.645× | 1.635× | 1.647× | 1.639× |
| 8,192 × 128 | 1.000× | 1.626× | 1.613× | 1.624× | 1.619× |

The geometric means across the four shapes were **1.511×** on the
[uniform study inputs](attention-full-uniform.json) and **1.505×** on the
[mixed controls](attention-full-mixed.json). These are local Apple M1
comparisons. The paper used an NVIDIA A30 and a different GPU baseline.
No M1 result contributes to its EPYC/A30 portability score.

## What each implementation does

[Mech 606f765846](https://github.com/mech-lang/mech/tree/606f765846a4b9d4d19c8822f3d947e867cadc46/hosts/gpu/src/array_aot/metal)
lifts independent row computations to tensor operations, checks dependencies
and chooses the tile sizes, storage and dispatch. It emits Metal shading
language and calls Metal for device compilation and execution. The runtime
checks the SIMD matrix lane layout before the first use. The measured
kernel combines two products, transformations and reductions without
allocating the full square intermediate. The largest shape would require
4 GiB for one such FP32 matrix.

The optimizer can move a common scalar factor outside a dot product.
When the running maximum increases, the exponential shift rescales all
prior contributions, including the denominator. This explicit FP32 mode
permits reassociation and fast math. Rounding can differ from the CPU.
The compiler operates on graph edges and shapes. It has no benchmark or
input-name switch. Its rectangular tests use other maps including sine,
a different normalization and a change of maximum between tiles.

The native control calls Apple's compiled, unmasked FP32
`scaledDotProductAttention` on the full input with scale 1, batch size one
and one head. Both paths read the same resident row-major buffers and use
separate output buffers. The [comparison host](../../m1/gpu/main.swift)
rotates launch order, runs four warmups per path and times 30 calls per
path at each size. Parsing, GPU pipeline construction, input preparation,
output poisoning, result checks and file transfers are outside the timers.
Both wall and GPU relative standard errors were below 0.5% in every case.

Apple's baseline printed `Failed to import MPS module` once per comparison
process on this system. The native executable compiled, every submitted
buffer completed with positive GPU timestamps, and every result passed
the CPU check. Mech's standalone Metal tests do not link MPS or MPSGraph.

## Validation

The [runner](../../m1_gpu.py) hashes both input distributions and compares
the freshly compiled CPU result against the [archived CPU outputs](../apple-m1-packed-rows/order.json).
It also compares all three pairs of results element by element and rejects
nonfinite values. Every call, including warmups, had to reproduce its own
first output byte for byte. Uniform outputs were identical on all paths.
The maximum absolute difference on mixed data was 6.38 × 10⁻⁸ between
Mech CPU and Mech GPU and 1.45 × 10⁻⁸ or less between Mech GPU and native
GPU. The acceptance limit was 2 × 10⁻⁶. The same kernel and plan hashes
were used for both input distributions at each shape.

## Reproduction

Use the compiler revision linked above and a macOS host with an Apple M1,
Swift 6.2, Metal and MPSGraph. Starting in this experiment directory,
set `mech` to the absolute path of that Mech checkout. These build flags
reduce compile time for the host tooling. The legacy flag selects the
original Metal host interface for this archived compiler revision. They do not set the optimization
level of the emitted CPU objects or GPU shader.

```sh
out="$(mktemp -d)"
(cd "$mech" && cargo build --locked --release -p mech-gpu --no-default-features \
  --features canonical-native-program --example fused_qualification \
  --config 'profile.release.package.mech-gpu.opt-level=0' \
  --config 'profile.release.package.mech-gpu.codegen-units=256' -j 3)
driver="$mech/target/release/examples/fused_qualification"
python3 "$mech/scripts/test-metal-array.py" "$driver"
swiftc -O -D LEGACY_ARRAY "$mech/hosts/gpu/src/array_aot/metal/MetalArray.swift" \
  m1/gpu/main.swift m1/gpu/Native.swift -o "$out/compare"
python3 m1_gpu.py --driver "$driver" --runner "$out/compare" --work "$out" --full --samples 30
python3 m1_gpu.py --driver "$driver" --runner "$out/compare" --work "$out" --full --samples 30 --mixed
python3 -m unittest test_m1_gpu
```

The unit tests recompute ratios and check the recorded results. The fresh
runs remain in `$out`. To inspect a generated plan and the full shader,
run the driver directly in a fresh directory.

```sh
"$driver" attention-f32.mec "$out/plan" metal \
  '{"Q":[16384,64],"K":[16384,64],"V":[16384,64]}' > "$out/plan-record.json"
python3 -c 'import json,sys; print(json.load(sys.stdin)["schedule"]["source"])' < "$out/plan-record.json"
```
