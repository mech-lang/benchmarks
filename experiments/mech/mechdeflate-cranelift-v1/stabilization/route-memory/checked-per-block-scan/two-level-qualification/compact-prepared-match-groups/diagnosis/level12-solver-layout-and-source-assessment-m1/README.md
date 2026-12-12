# Match-cost loop layout measurements

Each build uses the same Level 12 compression inputs and frozen streams. The fixture columns are warmed paired comparisons. Silesia measures one call per actor and input using the four-file subset, which begins with mr.

| Build | Forward fixtures | Reverse fixtures | Silesia wins | mr Mech / libdeflate | x-ray Mech / libdeflate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Paired baseline with relocated exit | 8/9 | 8/9 | 3/4 | 1.003908× | 0.999533× |
| Fused guard with multi-match fallthrough | 7/9 | 8/9 | 3/4 | 1.004566× | 0.999227× |
| Fused guard with inverted loop branch | 9/9 | 9/9 | 3/4 | 1.005276× | 0.997801× |

The original and reweighted solver objects share one SHA-256. The branch-inversion diagnostic changes two instructions and retains both control-flow targets. Each direct stream matched its frozen reference and independently inflated.
[Reweighted object hashes](weight-object-identity.json) · [Branch encoding receipt](inverted-instructions.json) · [Sampled regions](sampled-solver-regions.json)

The two frequency comparison unrolls and the arithmetic distance slot variant reached the packed-skip whole-entry admission refusal. Their patches and compiler reports preserve the evidence from that stage.
[Frequency comparison refusal](four-at-a-time-refusal.json) · [Counted group refusal](counted-groups-refusal.json) · [Arithmetic distance slot refusal](arithmetic-offset-slots-refusal.json)
