# Silesia replay of the Level 6 fixture speed recovery

The frozen [61-win worker](../short-encoding-cost-trials/README.md)
and the [first 81-win worker with fixture size parity](../large-parser-throughput/README.md)
reproduced the same compressed streams on all 81 fixtures in their
archived verification records. In this new paired Silesia run on the M1,
the two workers also produced identical streams on all 12 files.
The 81-win worker took 3.08% less time in the pooled aggregate.

| Worker | Forward seconds | Reverse seconds | Mean seconds | Compressed bytes |
| --- | ---: | ---: | ---: | ---: |
| Mech 61-win | 3.547370 | 3.546426 | 3.546898 | 68,294,539 |
| Mech 81-win | 3.438292 | 3.436775 | 3.437533 | 68,294,539 |
| libdeflate | 1.873974 | 1.874238 | 1.874106 | 67,509,984 |

Each traversal used one warmup per file and one timed block in each of
the six actor orders. Each block measured a fresh single call on preloaded
input. A traversal total sums the per-file medians, and the pooled
total averages the two traversal totals. An independent raw DEFLATE
decoder verified all inputs against the compressed streams.

Each worker recorded 0 of 12 timing wins against pinned libdeflate in
both traversals. The 81-win worker was faster than the 61-win worker on
10 of 12 files in both traversals, using the geometric
mean of the paired ratios within each traversal.

[Per-file results and worker identities](summary.json) ·
[All timing blocks and verified streams](observations.json.gz)

The earlier [1.069 s speed build](../../silesia-holdout-7/README.md)
also won 81 of 81 fixtures and produced 17.61% more Silesia bytes than
libdeflate. The subsequent [4.251 s size-matched build](../large-short-match-quality/README.md)
also won 81 of 81 fixtures and matched every libdeflate Silesia stream.
Those timings are from their respective historical runs.
