# Mech on Apple M1

[All N-body languages on the M1](nbody-m1.md)

**Mech = 1.000×** for each row. Higher is faster. Divide Mech seconds
by the comparison program's seconds. The [run notes](README.md) describe timing and validation.
Futhark supplies the reference on this page. See the separate
[optimized CPU baseline runs](../apple-m1-baselines/comparison.md) and [full dataset coverage](../../README.md#what-ran-on-the-apple-m1).

## Original Mech programs versus handwritten schedules

Auto uses the original Mech programs. The old schedules included 148 lines of Rust.
Repeat rows reverse the order for the second comparison and stay separate from the initial calls.
Seconds are means. Calls are per schedule. The last column divides auto seconds by manual seconds.
A value below 1 means the old schedule was slower. The [run notes](README.md) describe the controls.

| Input | Calls | Manual seconds | Auto seconds | Mech auto | Mech manual |
|---|---:|---:|---:|---:|---:|
| N-body 1,000 | 2 | 35.59397 | 32.69867 | 1.000× | 0.919× |
| N-body 10,000 | 2 | 28.26239 | 28.56810 | 1.000× | 1.011× |
| N-body 100,000 | 2 | 28.32372 | 28.74118 | 1.000× | 1.015× |
| [N-body 1,000 repeat](array-nbody-recheck.json) | 2 | 35.54951 | 33.35638 | 1.000× | 0.938× |
| [N-body 10,000 repeat](array-nbody-recheck.json) | 2 | 28.57057 | 28.22850 | 1.000× | 0.988× |
| [N-body 100,000 repeat](array-nbody-recheck.json) | 2 | 28.34015 | 28.22440 | 1.000× | 0.996× |
| Attention 8,192 × 128 | 2 | 0.77311 | 0.74605 | 1.000× | 0.965× |
| Attention 16,384 × 64 | 2 | 2.27010 | 2.14257 | 1.000× | 0.944× |
| Attention 16,384 × 128 | 2 | 3.09117 | 3.17035 | 1.000× | 1.026× |
| Attention 32,768 × 64 | 2 | 9.03219 | 8.76586 | 1.000× | 0.971× |
| [Attention 16,384 × 128 repeat](array-recheck.json) | 6 | 3.19205 | 2.99845 | 1.000× | 0.939× |

## Full N-body programs

The five-body row uses median process time over seven runs. Each CFAL row
is one cold call per implementation with four workers each. The repeats
use the rebuilt compiler and reverse the order of the three datasets.
Auto rows compile [nbody.mec](../../nbody.mec) directly. The other CFAL
rows use the earlier manual schedules. Every final position is checked
against Futhark. Failed calls have no timing.

| Case | Mech seconds | Futhark seconds | Mech | Futhark |
|---|---:|---:|---:|---:|
| [Benchmark Game, 5 × 50,000,000](five.json) | 1.22901 | 1.30727 | 1.000× | **0.940×** |
| [CFAL 1,000 × 100,000, auto SIMD, strict](array-1000.json) | 32.4526 | 40.7088 | 1.000× | **0.797×** |
| [CFAL 10,000 × 1,000, auto SIMD, strict](array-10000.json) | 28.9549 | 40.7566 | 1.000× | **0.710×** |
| [CFAL 100,000 × 10, auto SIMD, strict](array-100000.json) | 28.9942 | 39.843 | 1.000× | **0.728×** |
| [CFAL 1,000 × 100,000, auto SIMD, strict (first build)](array-first-1000.json) | 32.9448 | 40.621 | 1.000× | **0.811×** |
| [CFAL 10,000 × 1,000, auto SIMD, strict (first build)](array-first-10000.json) | 28.1813 | 39.6857 | 1.000× | **0.710×** |
| [CFAL 100,000 × 10, auto SIMD, strict (first build)](array-first-100000.json) | 28.4882 | 39.7676 | 1.000× | **0.716×** |
| [CFAL 1,000 × 100,000, destination SIMD, strict](dest-1000.json) | 35.6021 | 40.929 | 1.000× | **0.870×** |
| [CFAL 10,000 × 1,000, destination SIMD, strict](dest-10000.json) | 28.2368 | 40.8622 | 1.000× | **0.691×** |
| [CFAL 100,000 × 10, destination SIMD, strict](dest-100000.json) | 28.6066 | 40.4455 | 1.000× | **0.707×** |
| [CFAL 1,000 × 100,000, destination SIMD, strict (repeat)](repeat-1000.json) | 35.5858 | 43.0718 | 1.000× | **0.826×** |
| [CFAL 10,000 × 1,000, destination SIMD, strict (repeat)](repeat-10000.json) | 28.288 | 39.8607 | 1.000× | **0.710×** |
| [CFAL 100,000 × 10, destination SIMD, strict (repeat)](repeat-100000.json) | 28.0409 | 39.8467 | 1.000× | **0.704×** |
| [CFAL 1,000 × 100,000, source SIMD, strict](multi-1k.json) | 62.3702 | 40.9965 | 1.000× | **1.521×** |
| [CFAL 10,000 × 1,000, source SIMD, strict](multi-10k.json) | 55.1796 | 40.1297 | 1.000× | **1.375×** |
| [CFAL 100,000 × 10, source SIMD, strict](multi-100k.json) | 53.4066 | 40.936 | 1.000× | **1.305×** |
| [CFAL 100,000 × 10, source SIMD, fast](multi-100k-fast.json) | — | — | — | failed validation |

## Optimized single-worker CPU programs

All rows use FP32 for Attention and FP64 for MultiGrid and point coordinates.
Auto rows compile [attention-f32.mec](../../attention-f32.mec) directly.
Manual rows use the earlier separate tile and row kernels.
Full auto Attention rows with an archived reference reuse the matched M1 Futhark samples.
Each score divides mean Mech seconds by mean Futhark C seconds.
The small grid uses mgSAC. The full grids use the study’s mgNAS entry.
See [validation and timing details](README.md#optimized-single-worker-programs).

### Full inputs

| Program and input | Mech seconds | Futhark seconds | Mech | Futhark |
|---|---:|---:|---:|---:|
| [Attention 8,192 × 128, FP32, auto](array-attention-full.json) | 0.746051 | 11.9199 | 1.000× | **0.06259×** |
| [Attention 16,384 × 64, FP32, auto](array-attention-full.json) | 2.14257 | 22.3551 | 1.000× | **0.09584×** |
| [Attention 16,384 × 128, FP32, auto](array-attention-full.json) | 3.17035 | 52.7194 | 1.000× | **0.06014×** |
| [Attention 32,768 × 64, FP32, auto](array-attention-full.json) | 8.76586 | 94.9298 | 1.000× | **0.09234×** |
| [Attention 8,192 × 128, FP32, manual](packed-full.json) | 0.773109 | 11.9199 | 1.000× | **0.06486×** |
| [Attention 16,384 × 64, FP32, manual](packed-full.json) | 2.2701 | 22.3551 | 1.000× | **0.102×** |
| [Attention 16,384 × 128, FP32, manual](packed-full.json) | 3.09117 | 52.7194 | 1.000× | **0.05863×** |
| [Attention 32,768 × 64, FP32, manual](packed-full.json) | 9.03219 | 94.9298 | 1.000× | **0.09515×** |
| [MultiGrid A 256³ × 4](grid-full.json) | 4.68542 | 1.01329 | 1.000× | **4.624×** |
| [MultiGrid B 256³ × 20](grid-full.json) | 23.2666 | 5.0382 | 1.000× | **4.618×** |

### Smaller controls

| Program and input | Mech seconds | Futhark seconds | Mech | Futhark |
|---|---:|---:|---:|---:|
| [Attention 1,024 × 64, FP32, auto](array-attention.json) | 0.00891649 | 0.0830609 | 1.000× | **0.107×** |
| [Attention 1,024 × 64, FP32, manual](packed.json) | 0.00918576 | 0.0830698 | 1.000× | **0.111×** |
| [MultiGrid 16³ × 4](optimized-compact.json) | 0.00142216 | 0.00129027 | 1.000× | **1.102×** |
| [Quickhull circle, 1,024 points](optimized-compact.json) | 0.00018177 | 0.000433533 | 1.000× | **0.419×** |
| [Quickhull rectangle, 1,024 points](optimized-compact.json) | 0.000159542 | 0.0002066 | 1.000× | **0.772×** |
| [Quickhull quadratic, 1,024 points](optimized-compact.json) | 0.00280916 | 0.00105073 | 1.000× | **2.674×** |

## Earlier CPU comparisons and N-body controls

Each row compares mean warm times on the same input. The checked and compact
paths use 15 samples. Source SIMD uses 25. Other SIMD controls use 35 unless marked.
Single-worker rows use Futhark C.
Four-worker rows use Futhark multicore. No local row contributes a GPU pair.

| Program and input | Mech seconds | Futhark seconds | Mech | Futhark |
|---|---:|---:|---:|---:|
| [Auto SIMD strict, 1 worker, 1,000 × 3](array-control.json) | 0.00383582 | 0.00443874 | 1.000× | **0.864×** |
| [Auto SIMD strict, 4 workers, 1,000 × 3](array-1k-3.json) | 0.00150419 | 0.00145706 | 1.000× | **1.032×** |
| [Auto SIMD strict, 4 workers, 1,000 × 3 (350 calls)](array-1k-3-repeat.json) | 0.00118807 | 0.0012503 | 1.000× | **0.950×** |
| [Destination SIMD strict, 1 worker, 1,000 × 3](destinations.json) | 0.00377416 | 0.0044154 | 1.000× | **0.855×** |
| [Destination SIMD fast, 1 worker, 1,000 × 3](destinations.json) | 0.00334173 | 0.0044154 | 1.000× | **0.757×** |
| [Destination SIMD strict, 4 workers, 1,000 × 3](dest-1k-3.json) | 0.00144432 | 0.00130451 | 1.000× | **1.107×** |
| [Destination SIMD fast, 4 workers, 1,000 × 3](dest-1k-3.json) | 0.00136945 | 0.00130451 | 1.000× | **1.050×** |
| [Symmetric SIMD strict, 1 worker, 1,000 × 3](symmetric.json) | 0.0053748 | 0.00460714 | 1.000× | **1.167×** |
| [Symmetric SIMD fast, 1 worker, 1,000 × 3](symmetric.json) | 0.00551835 | 0.00460714 | 1.000× | **1.198×** |
| [Source SIMD strict, 1 worker, 1,000 × 3](fused.json) | 0.00637732 | 0.00442572 | 1.000× | **1.441×** |
| [Source SIMD fast, 1 worker, 1,000 × 3](fused.json) | 0.00576237 | 0.00442572 | 1.000× | **1.302×** |
| [Source SIMD strict, 4 workers, 1,000 × 3](multi-1k-3.json) | 0.0026628 | 0.00137956 | 1.000× | **1.930×** |
| [Source SIMD fast, 4 workers, 1,000 × 3](multi-1k-3.json) | 0.00242025 | 0.00137956 | 1.000× | **1.754×** |
| [Compact nbody-cells, 1000x3](compact.json) | 0.0260551 | 0.00472447 | 1.000× | **5.515×** |
| [Compact nbody-reduction, 1000x3](compact.json) | 0.0137905 | 0.00468907 | 1.000× | **2.941×** |
| [Compact multigrid, 16x4](compact.json) | 0.00350171 | 0.00142533 | 1.000× | **2.457×** |
| [Compact quickhull-compact, circle-1024](compact.json) | 0.000495761 | 0.000501933 | 1.000× | **0.988×** |
| [Compact quickhull-compact, rectangle-1024](compact.json) | 0.000299167 | 0.000204333 | 1.000× | **1.464×** |
| [Compact quickhull-compact, quadratic-1024](compact.json) | 0.0112012 | 0.00103327 | 1.000× | **10.841×** |
| [Compact attention-scalar-exp, 1024-64 (FP64 control)](compact.json) | 0.147874 | 0.0900693 | 1.000× | **1.642×** |
| [Checked nbody, 1000x3](local.json) | 0.118936 | 0.00444747 | 1.000× | **26.742×** |
| [Checked multigrid, 16x4](local.json) | 0.0173831 | 0.000626533 | 1.000× | **27.745×** |
| [Checked quickhull, circle-1024](local.json) | 0.0287788 | 0.000422667 | 1.000× | **68.089×** |
| [Checked quickhull, rectangle-1024](local.json) | 0.0225002 | 7.95333e-05 | 1.000× | **282.903×** |
| [Checked quickhull, quadratic-1024](local.json) | 0.405954 | 0.000703467 | 1.000× | **577.076×** |
| [Checked attention-f32, 1024-64](local.json) | 3.83072 | 0.0829941 | 1.000× | **46.157×** |

See [raw measurements from the study](published-relative.md)
and [CPU/GPU portability against the optimized baselines](scorecard.md).
