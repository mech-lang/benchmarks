# Level 6 M1 first-word match search

The qualified Mech build was sampled on Mr, X-ray, Mozilla, Webster, and Ooffice. Initial and lookahead search accounted for 43.9% of Mr's samples. A separate sample observed a five-byte minimum in 160 of 238 samples within Mr's initial variable-width word comparison. [Profile samples and mapped instructions](profiles.json.gz)

The variable-width test uses a complemented mask prepared with one fewer instruction.

## Full comparison

| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 1.772264 s | 1.773182 s | 1.873674 s | 81/81 | 10/12 |
| Reverse | 1.770527 s | 1.771941 s | 1.873077 s | 81/81 | 10/12 |
| Pooled | 1.771395 s | 1.772562 s | 1.873376 s | 81/81 in both | 10/12 in both |

Pooled Mech time was 0.94556× libdeflate. The matched comparison saved 1.17 ms and improved on the previous qualified time by 2.54 ms.
The remaining gap to 1.068877 s is 0.702518 s.

All 12 Silesia streams matched libdeflate byte for byte at 67,509,984 bytes.
The fixture streams remained 74 identical and 7 smaller.
All 93 outputs passed independent inflation and destination-prefix checks.
The refill bytes matched the previous qualified worker.

The per-file times average the two traversal medians. Ratios use the paired actor-order blocks.

| File | Mech | Paired Mech | libdeflate | Forward ratio | Reverse ratio | Pooled ratio |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| xml | 25.356 ms | 25.364 ms | 29.218 ms | 0.86507× | 0.86896× | 0.86701× |
| webster | 367.506 ms | 367.719 ms | 415.793 ms | 0.88379× | 0.88218× | 0.88298× |
| reymont | 71.297 ms | 71.335 ms | 80.981 ms | 0.88419× | 0.88270× | 0.88344× |
| dickens | 124.742 ms | 124.997 ms | 140.403 ms | 0.88654× | 0.88562× | 0.88608× |
| samba | 145.222 ms | 145.297 ms | 162.374 ms | 0.89503× | 0.89194× | 0.89348× |
| sao | 92.610 ms | 92.754 ms | 103.244 ms | 0.90068× | 0.90149× | 0.90108× |
| osdb | 70.825 ms | 70.897 ms | 78.139 ms | 0.90731× | 0.90468× | 0.90599× |
| nci | 135.922 ms | 135.752 ms | 148.873 ms | 0.91348× | 0.91207× | 0.91277× |
| mozilla | 457.474 ms | 457.621 ms | 464.327 ms | 0.98385× | 0.98312× | 0.98348× |
| ooffice | 71.384 ms | 71.448 ms | 71.972 ms | 0.99241× | 0.99031× | 0.99136× |
| mr | 106.144 ms | 106.276 ms | 99.630 ms | 1.06664× | 1.06467× | 1.06566× |
| x-ray | 102.912 ms | 103.101 ms | 78.421 ms | 1.31306× | 1.30990× | 1.31148× |

## All full comparisons

| Trial | Mech | mozilla forward | mozilla reverse | ooffice forward | ooffice reverse | Fixture wins in both | Silesia wins in both |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Test mismatching bytes through a complementary prefix mask | 1.771395 s | 0.98385× | 0.98312× | 0.99241× | 0.99031× | 81/81 | 10/12 |
| Return the retained match when a first-word retry ends | 1.772989 s | 0.98469× | 0.98304× | 0.99180× | 0.99365× | 81/81 | 10/12 |

## Seven-file screens

The screens covered mozilla, ooffice, mr, x-ray, osdb, sao, and webster.
Deltas sum the per-file median differences versus paired Mech. Per-file ratios use the paired blocks against libdeflate.

| Trial | Forward delta | Reverse delta | Mr forward | Mr reverse | X-ray forward | X-ray reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Set the comparison offset only when the first word matches | -0.041 ms | -1.883 ms | 1.06917× | 1.06462× | 1.30876× | 1.30949× |
| Test a five-byte minimum with an immediate mask | +9.049 ms | +8.166 ms | 1.07142× | 1.06955× | 1.31268× | 1.31443× |
| Test mismatching bytes through a complementary prefix mask | -0.788 ms | -0.707 ms | 1.06614× | 1.06620× | 1.30915× | 1.30854× |
| Combine the retained match exit and the complementary mask | +4.116 ms | +1.050 ms | 1.06414× | 1.06154× | 1.31202× | 1.31358× |
| Return the retained match when a first-word retry ends | -0.925 ms | -0.574 ms | 1.06811× | 1.06227× | 1.30888× | 1.31149× |
| Use a linear predecessor address within one ring segment | +3.935 ms | +3.416 ms | 1.06853× | 1.06512× | 1.31236× | 1.31222× |

The packaged replay reproduced the object and worker byte for byte and checked all 899 symbol addresses.

[Full scores and build identities](summary.json) · [Every timing block and stream check](observations.json.gz)

[Replay command](replay.py) · [Replay inputs](native-inputs.tar.gz) · [Replayed hashes](replay-hashes.json) · [Linked text comparison](replay-link-check.json)

[Previous qualified run](../prefix-shifts/README.md)

Run the replay with the frozen parent worker and the pinned link inputs.

```sh
python3 -B replay.py "$mech_replay_output" inverted-mask --base "$mech_frozen_parent" --host "$mech_fixture_host" --runtime "$mech_fixture_runtime" --allocator "$mech_allocator"
```
