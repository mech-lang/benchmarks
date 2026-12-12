# Short C11 invocations on Apple M1

The diagnostic uses the published two-level archive from compiler revision `090dfc28eda5566f8222b2f2d890bc119b4ea064`. Each selected fixture ran in four fresh processes with both implementation orders and three calls per process. Every call matched its frozen stream and inflated independently. The first Level 6 empty calls had a median of 24 minor page faults and 68.98 µs. By the third call the medians were zero faults and 1.79 µs. Libdeflate was faster on the first call in both implementation orders. [Published archive](../aarch64-bitfield-extract/package) · [Fresh-process observations](first-calls.json.gz) · [Driver](replay/first-call.c)

A separate runtime instrumented the C11 invocation at ten boundaries. The generated entry accounted for about 33 first-use minor faults on both Level 6 1 KiB prefixes and about 52 on both Level 12 prefixes. The instrumented invocation preparation and requirements added about five and three faults. The result returned the same frozen bytes. Checkpoint timings include the observer calls. [Checkpoint observations](checkpoints.json.gz) · [Instrumentation](checkpoints.patch.gz) · [Replay](replay/run-checkpoints.py)

The Level 6 contract has 609 work-expression nodes and Level 12 has 147. On those exact nodes, direct evaluation preserved the checked result and reduced the isolated Level 6 median from 2.77 to 2.26 µs and the Level 12 median from 0.485 to 0.393 µs. A second model used a validated index and checked arithmetic. A third measured the case where all results were proved to fit under a simultaneous 64 MiB input and prefix bound. All results are retained. [Isolated measurements](model.txt) · [Model and extracted inputs](replay)

## Runtime comparison

The runtime candidate retains the parsed port offset, evaluates each work operation directly and inlines the small capacity-aware loan wrappers. The encoder objects and allocator match the published build. The C11 consumer retained the exact work and backing boundaries and passed denial and retry. [Runtime change](runtime.patch.gz) · [Object and driver identities](identities.json) · [C11 consumer](shorter-consumer.txt)

The paired C11 screen used one observed warmup and two timed calls per fixture, with four timed calls for x-ray. Every measured stream matched its reference and inflated. The first fixture calls reached 53/81 versus 58/81 at Level 6 and 63/81 versus 67/81 at Level 12. The per-case median Mech elapsed change after warmup was under 1% at both levels. [Level 6 observations](runtime-level6.json.gz) · [Level 12 observations](runtime-level12.json.gz)

| Level | Suite | Archive wins | Candidate wins | Archive Mech / libdeflate ms | Candidate Mech / libdeflate ms |
| --- | --- | ---: | ---: | ---: | ---: |
| 6 | Fixtures | 62/81 | 70/81 | 48.106 / 60.653 | 32.920 / 57.668 |
| 6 | Silesia | 6/12 | 7/12 | 2,757.585 / 2,713.971 | 3,192.231 / 3,173.551 |
| 12 | Fixtures | 72/81 | 73/81 | 366.681 / 510.152 | 368.142 / 511.204 |
| 12 | x-ray | 0/1 | 0/1 | 361.638 / 361.569 | 364.584 / 363.763 |

The Level 6 Silesia libdeflate totals differed by 460 ms between links. Both sets exceeded the published direct pass by over 40%. These timings support investigating short invocation costs. They leave the release speed gain unresolved. [Published comparison](../aarch64-bitfield-extract/package#direct-comparison-against-libdeflate)
