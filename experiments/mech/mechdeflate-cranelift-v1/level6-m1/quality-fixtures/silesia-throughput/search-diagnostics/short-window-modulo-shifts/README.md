# Level 6 modulo-64 shifts in direct appends

The four direct-append blocks used nine explicit masks on integer shift
counts. Cranelift's 64-bit shifts already apply the same modulo-64 rule.
Removing the masks preserved 2,400 native append checks and all 93
linked compressed streams with destination prefixes.

The four blocks emit eight fewer instructions in total. Register allocation
changed elsewhere in the parser and its size grew from 117,856 to 118,276
bytes. The full four-file screen took 2.79 ms longer in the forward
direction and 2.46 ms longer in reverse than paired Mech.

| File | Mech | Paired Mech | libdeflate | Mech / libdeflate forward | Mech / libdeflate reverse |
| --- | ---: | ---: | ---: | ---: | ---: |
| xml | 28.537 ms | 28.414 ms | 29.255 ms | 0.97860× | 0.97209× |
| reymont | 81.937 ms | 81.609 ms | 81.729 ms | 1.00539× | 1.00106× |
| webster | 423.145 ms | 421.855 ms | 416.182 ms | 1.01515× | 1.01598× |
| dickens | 143.299 ms | 142.416 ms | 141.237 ms | 1.01588× | 1.01602× |

The table averages the per-direction medians for absolute times and uses
paired actor-order scores for the ratios. XML was the sole libdeflate win
in both directions.

[Scores and build identities](summary.json) · [All timing blocks and stream checks](observations.json.gz) ·
[Saved Cranelift input, layout, and build recipe](native-inputs.tar.gz) ·
[Paired Mech build and full timing](../short-numeric-phase/README.md)
