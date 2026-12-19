# Native work and context reuse on M1

| Level | Panel | Reused before → after | Fresh before → after |
|---|---|---:|---:|
| 6 | Fixtures | 69 → 69 of 81 | 79 → 80 of 81 |
| 6 | Silesia | 12 → 10 of 12 | 12 → 10 of 12 |
| 12 | Fixtures | 76 → 76 of 81 | 81 → 81 of 81 |
| 12 | Silesia | 12 → 11 of 12 | 12 → 12 of 12 |

[Candidate 3 failed the joint test](../results/before-after-3/README.md). All pinned output checks passed. The default build was rejected before timing.

## Repeated-call profiles on Apple M1

The Level 6 eight-byte call took 222 ns with a reused context. About 30 ns was in heap setup, invocation and cleanup, 16 ns in budget functions, 40 ns in allocation and transfer, and 38 ns in copying or clearing memory. Only about 21 ns was in generated code. The 128-byte and 1,024-byte inputs spent most of their time in generated code.

The table gives estimated nanoseconds. Each column multiplies the share of 6,000 main-thread program-counter samples by the [independently timed v3 median](../results/m1-baseline/ledger.csv). The unusually slow first Level 6 empty fixture raises every estimate in its row. Sampling cannot separate individual atomics, inlined operations or the callers of shared memory routines. No timing decision uses a sampling run.

|Level|Case|Total ns|Requirements|Heap|Budget|Allocation|Copies|Generated|Other|
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
|6|empty|503.3|23.1|71.1|43.0|91.9|84.3|40.3|149.5|
|6|seven-stored-prefix|225.5|11.4|31.2|16.7|39.7|40.3|23.5|62.7|
|6|eight-literals|222.3|12.0|29.7|16.2|39.6|38.2|21.2|65.5|
|6|128-biased-dynamic|6415.2|25.7|26.7|68.4|607.3|225.6|5018.8|442.6|
|6|reymont-prefix-1024|12274.9|10.2|38.9|49.1|615.8|405.1|10808.0|347.8|
|6|prefix-periodic-1024|7337.4|18.3|31.8|73.4|700.7|200.6|5715.8|596.8|
|12|empty|221.3|11.4|34.1|19.6|45.6|42.3|3.9|64.4|
|12|seven-stored-prefix|200.8|11.2|29.4|18.7|40.9|36.9|3.2|60.4|
|12|eight-literals|9735.6|26.0|22.7|86.0|671.8|269.4|1689.1|6970.7|
|12|128-biased-dynamic|14057.3|18.7|25.8|93.7|951.2|452.2|6171.1|6344.5|
|12|reymont-prefix-1024|53697.6|17.9|0.0|116.3|1297.7|653.3|45285.0|6327.4|
|12|prefix-periodic-1024|27399.2|4.6|27.4|205.5|1292.3|703.2|18964.8|6201.4|

[Raw addresses and decoded symbol counts](m1-initial) · [Classifier](summarize.py) · [Protocol](PLAN.md) · [Pinned build](baseline.json)

The collector sampled the original tuned qualification 04 on macOS 27.2.1, using Apple clang 17 and the archived rustc 1.96.0-nightly build. Every repeated call used a single compression thread. A separate sampler thread sent the interrupts. Process CPU and elapsed ns per call for the normal uninstrumented worker are in the v3 ledger.
