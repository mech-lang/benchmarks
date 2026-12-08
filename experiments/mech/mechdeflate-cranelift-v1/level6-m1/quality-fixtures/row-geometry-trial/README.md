# Explicit row shapes in the Level 6 encoder

The canonical source compiler now retains the constant dimension in a
matrix kind such as `<[u8]:1,_>`. The focused shape tests and the other
canonical source semantics tests passed, for a total of 147 tests.
[Compiler patch](compiler.patch) · [Test output](canonical-source-semantics.log.gz)

The source trial used the patched front end and the existing retained
program planner, followed by the frozen Cranelift backend and benchmark
profile. The unmodified source produced the exact incumbent bytecode,
native object and worker. Declaring row shapes only on bytes and declaring
them on all unsigned matrices produced the same bytecode and machine code.
[Planner source](plan.rs) · [Compiler profile](../match-table-trials/compiler.mcfg) · [Build identities](build-pins.json)

The row-only incumbent and the row-only four-byte parser independently
verified all 81 streams. Each produced 77 streams identical to libdeflate
and four smaller streams. Both builds were timed on eight selected
fixtures in both traversals, with a warmup and one cycle through every
actor order.

| Encoder | 1 MiB natural fixture time over libdeflate | Recovered wins |
| --- | ---: | ---: |
| Incumbent | 2.114× | 0 |
| Incumbent with row shapes | 2.124× | 0 |
| Four-byte parser | 2.032× | 0 |
| Four-byte parser with row shapes | 2.017× | 0 |

[Absolute times and actor orders](observations.json.gz) · [All 81 stream hashes](verified.json.gz) · [Incumbent with row shapes bytecode](bytes.mecb.gz) · [Four-byte parser with row shapes bytecode](four-byte.mecb.gz)

The Mech capture put 1,403 of 1,488 main-thread samples in the generated
encoder body. The hottest offsets lie in the predecessor search near
the length checks and stack reloads for the current and candidate
byte windows. Libdeflate recorded 1,399 of 1,544 samples directly in
its lazy parser. [Mech CPU sample](mech-1m.sample.txt.gz) · [libdeflate CPU sample](libdeflate-1m.sample.txt.gz)

The follow-up computed both window origins before walking predecessors
and declared the exact history extent. It passed both fixture gates on
61 inputs and the size gate on all 81 inputs.
[Full retest](search-window/README.md)
