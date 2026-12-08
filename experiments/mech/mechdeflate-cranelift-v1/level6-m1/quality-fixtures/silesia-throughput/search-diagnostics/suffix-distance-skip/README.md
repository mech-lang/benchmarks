# Level 6 M1 predecessor search

The suffix-bound builds debit one visit for each excluded predecessor. The alternating-register builds use the same predecessor links and visit order.

The qualified time is 1.771395 s. The trimmed retry took 1.772408 s.

The measured builds reproduced all 93 streams and passed independent inflation and prefix checks.

The screens covered mozilla, ooffice, mr, x-ray, osdb, sao, and webster.
Deltas sum the per-file median differences versus paired Mech. Per-file ratios use the paired blocks against libdeflate.

| Trial | Forward delta | Reverse delta | Mr forward | Mr reverse | X-ray forward | X-ray reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Check the suffix bound in the existing retry entry | +33.951 ms | +32.486 ms | 1.08150× | 1.07943× | 1.31625× | 1.31409× |
| Skip leading predecessors ruled out by the indexed suffix | +32.385 ms | +32.461 ms | 1.08623× | 1.08269× | 1.31887× | 1.31412× |
| Alternate candidate registers with separate retry checks | +5.223 ms | +3.965 ms | 1.07048× | 1.06508× | 1.31054× | 1.30921× |
| Alternate candidate registers and combine the retry checks | +9.160 ms | +9.554 ms | 1.07759× | 1.07792× | 1.31351× | 1.31311× |
| Skip the first predecessor ruled out by the indexed suffix | +21.296 ms | +20.679 ms | 1.08186× | 1.07637× | 1.30914× | 1.31475× |
| Remove the redundant retry width check and link copy | +0.621 ms | -1.225 ms | 1.06195× | 1.07476× | 1.30505× | 1.30493× |

## Full trimmed-retry comparison

| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins | Mr | X-ray |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Forward | 1.772794 s | 1.772442 s | 1.875360 s | 81/81 | 10/12 | 1.05689× | 1.30509× |
| Reverse | 1.772021 s | 1.773583 s | 1.874387 s | 81/81 | 10/12 | 1.06527× | 1.30609× |
| Pooled | 1.772408 s | 1.773012 s | 1.874874 s | 81/81 in both | 10/12 in both | 1.06107× | 1.30559× |

[Full scores and build identities](summary.json) · [Every timing block and stream check](observations.json.gz)

[Replay script](replay.py) · [Replay inputs](native-inputs.tar.gz)

[Previous qualified build](../retained-match-search/README.md)

The packaged replay produced the measured trimmed-retry worker byte for byte.
[Replayed hashes](replay-hashes.json) · [Linked text comparison](replay-link-check.json)

[Packed history refill and probe measurements](../paired-history-refill/README.md)
