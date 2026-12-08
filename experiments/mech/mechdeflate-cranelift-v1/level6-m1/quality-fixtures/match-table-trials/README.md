# Level 6 match table trials on Apple M1

The stored-span encoder remains the best verified candidate. Its full
fixture run passed compressed size on 81 of 81 inputs and passed both
compressed size and runtime on 61 of 81 inputs.

Each trial timed eight fixtures in both traversal orders. Every actor
performed a warmup and used each balanced order once. The extension
trial used two cycles. zlib independently verified each stream in the
timing runs. The tagged predecessor builds also passed all 81 independent
stream checks and reproduced every stream from the stored-span encoder.

| Trial | 1 MiB natural fixture time vs libdeflate | Incumbent in same run | Recovered wins |
| --- | ---: | ---: | ---: |
| Fixed history extent | 2.129× | 2.122× | 0 |
| Row wrapper | 2.106× | 2.122× | 0 |
| Tagged predecessor | 2.806× | 2.114× | 0 |
| Tagged predecessor with fixed history | 2.807× | 2.114× | 0 |
| Tagged predecessor with batched insertions | 2.810× | 2.114× | 0 |
| Match extension within the known span | 2.125× | 2.125× | 0 |

The observation archive contains absolute block times, invocation counts,
orderings, warmups, per-stream hashes, and build identities. Rebuild these
trials with the frozen compiler, the shared Level 6 assembler and writer,
and the compiler profile recorded here. The Silesia holdout is pending a
candidate that qualifies on both fixture gates.

[All observations and build hashes](observations.json.gz) · [Source variants](sources) · [Compiler profile](compiler.mcfg) · [Fixture measurement helper](../../fixture-parity/measure.py)
