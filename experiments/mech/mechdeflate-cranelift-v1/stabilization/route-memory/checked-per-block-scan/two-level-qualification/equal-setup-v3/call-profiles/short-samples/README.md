# The argument checks were the largest sampled stage

The nine short reused losses produced 108,000 main-thread instruction samples on M1. The leading stage was the five overlap checks and the pointer, length and capacity validation that precede them. The two generated scalar projections accounted for 1,964 samples together. All 18 preflight and postflight checks matched the pinned results. No latency estimate comes from the sampler.

| Stage | Samples | Share |
|---|---:|---:|
| Argument ranges inside invoke | 24,514 | 22.70% |
| Port order, loan assembly and admission inside invoke | 12,486 | 11.56% |
| Matched batch loop | 13,342 | 12.35% |
| Thread-local resolver plus active scope check | 12,362 | 11.45% |
| Result init, view and release | 20,141 | 18.65% |
| Exact copies and word stores inside invoke | 7,158 | 6.63% |
| Scalar projections | 1,964 | 1.82% |
| Remaining instructions | 16,033 | 14.85% |

The [diagnostic sampler](PLAN.md) ran on the [check18 archive](../fixture-check/check18/manifest.json) with a separate signal thread and 512 calls per timer check. Each call initialized, invoked, viewed and released the result. The shares weight the nine inputs equally. The signal can land after a stalled instruction, and its timing relative to the loop can bias the distribution. No work budget or overlap check may be removed on the strength of the profile.

The [raw addresses and symbol counts](m1/) cover every sample. [stages.py](stages.py) partitions the invocation symbol by half-open instruction ranges from the linked binary. It verifies its totals against the symbol counts. Recompute [invocation.csv](m1/invocation.csv) in a new copy without that file. See [the separate matched measurements](../fixture-check/results18/README.md) for elapsed time, process CPU, thread counts and regressions.
