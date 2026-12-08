# Inlined checked Level 6 search on Apple M1

The compiler performs local CFG cleanup on two outlined suffix searches and inlines their verified native IR.
Object and worker replay reproduced the timed build byte for byte.

The candidate reproduced 81 incumbent fixture streams and destination prefixes.
It won 81/81 forward and 81/81 reverse.
74 fixture streams matched libdeflate and 7 were smaller.
The closest result was `prefix-natural-1048576` at 0.9896× libdeflate's time.

All 12 Silesia files matched libdeflate byte for byte and passed independent inflation.
The paired comparison used a warmup and all six actor orders in both traversals.

| Run | Candidate | Paired Mech | libdeflate | Candidate / libdeflate |
| --- | ---: | ---: | ---: | ---: |
| Both Mech builds | 3.075295 s | 3.086182 s | 2.001011 s | 1.5369× |
| Candidate and libdeflate | 2.846516 s | — | 1.900564 s | 1.4977× |

The paired candidate used 0.35% less time than the previous worker.
The elapsed target is 1.068877 s.

[Per-file results](summary.json) · [Raw timing blocks](observations.json.gz) · [Build pins](build-pins.json) · [Compiler trials](../README.md)
