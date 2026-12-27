# Mech on Apple M1

**Futhark = 1.000×** for each row. Higher is faster. Divide Futhark seconds
by Mech seconds. Click a case for raw observations. The [run notes](README.md)
describe the compiler paths, numerical checks and remaining limitations.

## Full N-body programs

The five-body row uses median process time over seven runs. Each CFAL row
is one cold call per implementation with four workers each. The repeats
use the rebuilt compiler and reverse the order of the three datasets.
Mech generates the arithmetic. A Rust host schedules the tiles. We checked
every final position against Futhark and excluded failed calls from timing.

| Case | Mech seconds | Futhark seconds | Mech speed |
|---|---:|---:|---:|
| [Benchmark Game, 5 × 50,000,000](five.json) | 1.22901 | 1.30727 | **1.064×** |
| [CFAL 1,000 × 100,000, destination SIMD, strict](dest-1000.json) | 35.6021 | 40.929 | **1.150×** |
| [CFAL 10,000 × 1,000, destination SIMD, strict](dest-10000.json) | 28.2368 | 40.8622 | **1.447×** |
| [CFAL 100,000 × 10, destination SIMD, strict](dest-100000.json) | 28.6066 | 40.4455 | **1.414×** |
| [CFAL 1,000 × 100,000, destination SIMD, strict (repeat)](repeat-1000.json) | 35.5858 | 43.0718 | **1.210×** |
| [CFAL 10,000 × 1,000, destination SIMD, strict (repeat)](repeat-10000.json) | 28.288 | 39.8607 | **1.409×** |
| [CFAL 100,000 × 10, destination SIMD, strict (repeat)](repeat-100000.json) | 28.0409 | 39.8467 | **1.421×** |
| [CFAL 1,000 × 100,000, source SIMD, strict](multi-1k.json) | 62.3702 | 40.9965 | **0.6573×** |
| [CFAL 10,000 × 1,000, source SIMD, strict](multi-10k.json) | 55.1796 | 40.1297 | **0.7273×** |
| [CFAL 100,000 × 10, source SIMD, strict](multi-100k.json) | 53.4066 | 40.936 | **0.7665×** |
| [CFAL 100,000 × 10, source SIMD, fast](multi-100k-fast.json) | — | — | failed validation |

## Smaller CPU comparisons

Each row compares mean warm times on the same input. The checked and compact
paths use 15 samples. Source SIMD uses 25. Destination and symmetric SIMD use 35.
Single-worker rows use Futhark C.
Four-worker rows use Futhark multicore. No local row contributes a GPU pair.

| Program and input | Mech seconds | Futhark seconds | Mech speed |
|---|---:|---:|---:|
| [Destination SIMD strict, 1 worker, 1,000 × 3](destinations.json) | 0.00377416 | 0.0044154 | **1.170×** |
| [Destination SIMD fast, 1 worker, 1,000 × 3](destinations.json) | 0.00334173 | 0.0044154 | **1.321×** |
| [Destination SIMD strict, 4 workers, 1,000 × 3](dest-1k-3.json) | 0.00144432 | 0.00130451 | **0.9032×** |
| [Destination SIMD fast, 4 workers, 1,000 × 3](dest-1k-3.json) | 0.00136945 | 0.00130451 | **0.9526×** |
| [Symmetric SIMD strict, 1 worker, 1,000 × 3](symmetric.json) | 0.0053748 | 0.00460714 | **0.8572×** |
| [Symmetric SIMD fast, 1 worker, 1,000 × 3](symmetric.json) | 0.00551835 | 0.00460714 | **0.8349×** |
| [Source SIMD strict, 1 worker, 1,000 × 3](fused.json) | 0.00637732 | 0.00442572 | **0.694×** |
| [Source SIMD fast, 1 worker, 1,000 × 3](fused.json) | 0.00576237 | 0.00442572 | **0.768×** |
| [Source SIMD strict, 4 workers, 1,000 × 3](multi-1k-3.json) | 0.0026628 | 0.00137956 | **0.5181×** |
| [Source SIMD fast, 4 workers, 1,000 × 3](multi-1k-3.json) | 0.00242025 | 0.00137956 | **0.57×** |
| [Compact nbody-cells, 1000x3](compact.json) | 0.0260551 | 0.00472447 | **0.1813×** |
| [Compact nbody-reduction, 1000x3](compact.json) | 0.0137905 | 0.00468907 | **0.34×** |
| [Compact multigrid, 16x4](compact.json) | 0.00350171 | 0.00142533 | **0.407×** |
| [Compact quickhull-compact, circle-1024](compact.json) | 0.000495761 | 0.000501933 | **1.012×** |
| [Compact quickhull-compact, rectangle-1024](compact.json) | 0.000299167 | 0.000204333 | **0.683×** |
| [Compact quickhull-compact, quadratic-1024](compact.json) | 0.0112012 | 0.00103327 | **0.09225×** |
| [Compact attention-scalar-exp, 1024-64 (FP64 control)](compact.json) | 0.147874 | 0.0900693 | **0.6091×** |
| [Checked nbody, 1000x3](local.json) | 0.118936 | 0.00444747 | **0.03739×** |
| [Checked multigrid, 16x4](local.json) | 0.0173831 | 0.000626533 | **0.03604×** |
| [Checked quickhull, circle-1024](local.json) | 0.0287788 | 0.000422667 | **0.01469×** |
| [Checked quickhull, rectangle-1024](local.json) | 0.0225002 | 7.95333e-05 | **0.003535×** |
| [Checked quickhull, quadratic-1024](local.json) | 0.405954 | 0.000703467 | **0.001733×** |
| [Checked attention-f32, 1024-64](local.json) | 3.83072 | 0.0829941 | **0.02167×** |

See [all five published languages relative to Futhark](published-relative.md)
and [CPU/GPU portability against the optimized baselines](scorecard.md).
