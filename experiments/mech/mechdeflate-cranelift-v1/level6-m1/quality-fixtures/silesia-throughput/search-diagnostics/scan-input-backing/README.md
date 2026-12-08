# Level 6 M1 input backing and head selection

Mozilla and ooffice were sampled on workers with the pinned parser or reference text. Samples clustered at the initial query, match return, and literal continuation. Nearby loads and branches affect where a stall appears. [Profile samples and mapped locations](profiles.json.gz)

The prepared scan retains the input backing across literal updates. The ordinary scan setup and cold reentry load it.
The narrow scan uses the high bits of the head gaps to evaluate the long check independently of the short check.
Lookahead uses the known minimum at its existing split to specialize each check.

## Full comparison

| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 1.892696 s | 1.908380 s | 1.873948 s | 81/81 | 8/12 |
| Reverse | 1.891990 s | 1.909836 s | 1.873903 s | 81/81 | 8/12 |
| Pooled | 1.892343 s | 1.909108 s | 1.873925 s | 81/81 in both | 8/12 in both |

Pooled Mech time was 1.00983× libdeflate. The matched comparison saved 16.76 ms and improved on the previous qualified time by 18.44 ms.
The remaining gap to 1.068877 s is 0.823466 s.

All 12 Silesia streams matched libdeflate byte for byte at 67,509,984 bytes.
The fixture streams remained 74 identical and 7 smaller.
All 93 outputs passed independent inflation and destination-prefix checks.
The refill bytes matched the previous qualified worker.

The per-file times average the two traversal medians. Ratios use the paired actor-order blocks.

| File | Mech | Paired Mech | libdeflate | Forward ratio | Reverse ratio | Pooled ratio |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| xml | 26.507 ms | 26.659 ms | 29.182 ms | 0.90736× | 0.91036× | 0.90886× |
| reymont | 76.277 ms | 76.907 ms | 81.221 ms | 0.93785× | 0.93941× | 0.93863× |
| webster | 390.081 ms | 393.189 ms | 416.043 ms | 0.93845× | 0.94073× | 0.93959× |
| dickens | 132.855 ms | 133.969 ms | 140.658 ms | 0.94439× | 0.94619× | 0.94529× |
| samba | 154.250 ms | 155.510 ms | 162.601 ms | 0.94913× | 0.94878× | 0.94896× |
| nci | 141.650 ms | 142.313 ms | 148.660 ms | 0.95399× | 0.95107× | 0.95253× |
| osdb | 75.651 ms | 76.378 ms | 78.156 ms | 0.96851× | 0.96857× | 0.96854× |
| sao | 100.965 ms | 101.963 ms | 102.570 ms | 0.98483× | 0.98316× | 0.98400× |
| mozilla | 489.997 ms | 494.343 ms | 464.700 ms | 1.05370× | 1.05373× | 1.05372× |
| ooffice | 76.654 ms | 77.399 ms | 71.966 ms | 1.06660× | 1.06633× | 1.06647× |
| mr | 114.028 ms | 115.283 ms | 99.692 ms | 1.14389× | 1.14154× | 1.14272× |
| x-ray | 113.428 ms | 115.194 ms | 78.477 ms | 1.44893× | 1.44578× | 1.44736× |

## All full comparisons

| Trial | Mech | mozilla forward | mozilla reverse | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | --- | --- |
| Apply the same admission arithmetic in lookahead | 1.892343 s | 1.05370× | 1.05373× | 81/81 and 81/81 | 8/12 and 8/12 |
| Evaluate the short and long admission checks independently | 1.902162 s | 1.05924× | 1.05728× | 81/81 and 81/81 | 8/12 and 8/12 |

## Seven-file screens

The screens covered mozilla, ooffice, mr, x-ray, osdb, sao, and webster.
Deltas sum the per-file median differences versus paired Mech.

| Trial | Forward delta | Reverse delta | mozilla forward | mozilla reverse | sao forward | sao reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Carry the input backing through match lookups and literal updates | -1.973 ms | -1.389 ms | 1.06198× | 1.05540× | 0.99346× | 0.99048× |
| Carry the history backing through literal updates | +1.338 ms | +0.453 ms | 1.06617× | 1.06020× | 0.99483× | 0.99508× |
| Send each scan mode to its known search entry | -12.741 ms | -14.427 ms | 1.05527× | 1.05173× | 0.98392× | 0.98640× |
| Load the query alongside the history heads | +0.045 ms | -0.580 ms | 1.06470× | 1.06362× | 0.99462× | 0.99404× |
| Apply the same admission arithmetic in lookahead | -14.381 ms | -14.624 ms | 1.05384× | 1.05219× | 0.98464× | 0.98398× |
| Evaluate the short and long admission checks independently | -5.527 ms | -5.635 ms | 1.05752× | 1.05952× | 0.98778× | 0.98658× |
| Check for a missing three-byte head before reading the long head | +22.470 ms | +21.865 ms | 1.08363× | 1.08287× | 1.05284× | 1.04455× |

The packaged replay reproduced the object and worker byte for byte and checked all 899 symbol addresses.

[Full scores and build identities](summary.json) · [Every timing block and stream check](observations.json.gz)

[Replay command](replay.py) · [Replay inputs](native-inputs.tar.gz) · [Replayed hashes](replay-hashes.json) · [Linked text comparison](replay-link-check.json)

[Previous qualified run](../known-match-returns/README.md)

Run the replay with the frozen parent worker and the pinned link inputs.

```sh
python3 -B replay.py "$mech_replay_output" lookahead-admission --base "$mech_frozen_parent" --host "$mech_fixture_host" --runtime "$mech_fixture_runtime" --allocator "$mech_allocator"
```
