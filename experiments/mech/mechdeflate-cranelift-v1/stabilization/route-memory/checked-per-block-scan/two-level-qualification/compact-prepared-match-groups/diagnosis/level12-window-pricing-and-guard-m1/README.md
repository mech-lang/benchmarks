# Level 12 payload guard and deferred pricing on M1

Both diagnostic objects passed checked emission. Their C11 links used the same public invocation, pinned input and libdeflate build as the preceding conditional-backedge archive. Each x-ray comparison used one warmup per actor and archive and measured both actor orders. Each focused fixture traversal used balanced actor slots. The stored observations include every outcome and the stream checks.

| Candidate | First actor | Prior Mech ms | Prior libdeflate ms | Candidate Mech ms | Candidate libdeflate ms |
| --- | --- | ---: | ---: | ---: | ---: |
| Writer guard | mech | 344.703 | 345.299 | 345.180 | 345.380 |
| Writer guard | libdeflate | 345.290 | 345.335 | 346.801 | 345.131 |
| Deferred pricing | mech | 345.729 | 345.153 | 342.748 | 345.054 |
| Deferred pricing | libdeflate | 361.674 | 345.301 | 343.745 | 345.072 |

The writer guard forwarded empty writes on short inputs. The check remained inside the token loop and x-ray lost in both orders. The deferred pricing candidate restored the earlier writer and let blocks up to one Deflate history window run the existing fixed-price test. It beat libdeflate on x-ray in both orders. The distribution-change and random-prefix fixtures still lost.

| Candidate | Fixture | Prior forward | Prior reverse | Candidate forward | Candidate reverse |
| --- | --- | ---: | ---: | ---: | ---: |
| Writer guard | `16384-distribution-change` | 1.019428× | 0.966995× | 1.021150× | 1.001714× |
| Writer guard | `prefix-natural-1024` | 0.983736× | 0.985735× | 0.989160× | 0.990689× |
| Writer guard | `prefix-random-16384` | 1.025374× | 0.922786× | 0.972240× | 0.982520× |
| Deferred pricing | `16384-distribution-change` | 1.024103× | 0.981339× | 1.010572× | 1.004121× |
| Deferred pricing | `prefix-natural-1024` | 0.981838× | 0.979121× | 0.997876× | 0.993339× |
| Deferred pricing | `prefix-random-16384` | 1.016215× | 0.906676× | 1.031447× | 1.000004× |

Times in the fixture table are paired Mech time divided by pinned libdeflate time. A ratio below 1× is a win. Both cases remain focused diagnostic results. The random-prefix reverse result was within 0.001% of a tie.

[Guard x-ray](writer-guard-x-ray.json) · [Pricing x-ray](deferred-pricing-x-ray.json) · [Inputs and object hashes](identities.json) · [Evidence checksums](files.sha256)
