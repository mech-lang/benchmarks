# Level 6 M1 prepared scan and match returns

Long search exits with a proven match take the accept path directly. Other verified long exits check for a nonzero distance.
The selected long search uses the history backing already loaded for the heads.
The prepared scan admits its stop only when the logical length fits the backing. Each position within that stop already admits a four-byte query.
The scan's 258-byte tail also supplies the initial search extent. Lookahead retains its own extent check.

## Full comparison

| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 1.911980 s | 1.915014 s | 1.875242 s | 81/81 | 8/12 |
| Reverse | 1.909592 s | 1.913040 s | 1.876174 s | 81/81 | 8/12 |
| Pooled | 1.910786 s | 1.914027 s | 1.875708 s | 81/81 in both | 8/12 in both |

Pooled Mech time was 1.01870× libdeflate. The matched comparison saved 3.24 ms and improved on the previous qualified time by 0.84 ms.
The remaining gap to 1.068877 s is 0.841909 s.

All 12 Silesia streams matched libdeflate byte for byte at 67,509,984 bytes.
The fixture streams remained 74 identical and 7 smaller.
All 93 outputs passed independent inflation and destination-prefix checks.
The refill bytes matched the previous qualified worker.

The per-file times average the two traversal medians. Ratios use the paired actor-order blocks.

| File | Mech | Paired Mech | libdeflate | Forward ratio | Reverse ratio | Pooled ratio |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| xml | 26.702 ms | 26.710 ms | 29.294 ms | 0.91274× | 0.91205× | 0.91240× |
| webster | 393.465 ms | 393.682 ms | 416.463 ms | 0.94483× | 0.94277× | 0.94380× |
| reymont | 77.018 ms | 77.114 ms | 81.582 ms | 0.95013× | 0.94016× | 0.94513× |
| dickens | 134.288 ms | 134.200 ms | 140.760 ms | 0.95057× | 0.95282× | 0.95169× |
| samba | 155.565 ms | 155.735 ms | 162.547 ms | 0.95679× | 0.95732× | 0.95706× |
| nci | 142.365 ms | 142.429 ms | 148.684 ms | 0.95865× | 0.95559× | 0.95712× |
| osdb | 77.152 ms | 77.757 ms | 78.978 ms | 0.97684× | 0.97810× | 0.97747× |
| sao | 101.934 ms | 102.287 ms | 102.566 ms | 0.99491× | 0.99268× | 0.99379× |
| mozilla | 494.386 ms | 495.699 ms | 464.709 ms | 1.06165× | 1.06121× | 1.06143× |
| ooffice | 77.420 ms | 77.528 ms | 72.135 ms | 1.06819× | 1.07309× | 1.07064× |
| mr | 115.175 ms | 115.522 ms | 99.619 ms | 1.15593× | 1.15607× | 1.15600× |
| x-ray | 115.315 ms | 115.363 ms | 78.371 ms | 1.47451× | 1.46730× | 1.47090× |

## All full comparisons

| Trial | Mech | mozilla forward | mozilla reverse | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | --- | --- |
| Reuse the scan bound for initial long search | 1.910786 s | 1.06165× | 1.06121× | 81/81 and 81/81 | 8/12 and 8/12 |
| Carry the literal stop in an integer register | 1.910119 s | 1.06305× | 1.06539× | 81/81 and 81/81 | 8/12 and 8/12 |
| Reuse the proven length range when scoring lookahead | 1.908901 s | 1.06525× | 1.06291× | 81/81 and 81/81 | 8/12 and 8/12 |

The selected build took 1.06143× libdeflate's Mozilla time. The trial “Reuse the proven length range when scoring lookahead” had the lowest Silesia total of 1.908901 s, with Mozilla at 1.06408×.

Use `bounded-score` in the replay command to rebuild that trial. [Replayed hashes for the lowest total](fastest-replay-hashes.json)

## Seven-file screens

The screens covered mozilla, ooffice, mr, x-ray, osdb, sao, and webster.
Deltas sum the per-file median differences versus paired Mech.

| Trial | Forward delta | Reverse delta | mozilla forward | mozilla reverse | sao forward | sao reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Reuse the proven length range when scoring lookahead | -1.791 ms | -3.324 ms | 1.06184× | 1.06253× | 0.99385× | 0.99190× |
| Carry the history backing into the selected search | -0.570 ms | -1.567 ms | 1.06433× | 1.06367× | 0.99645× | 0.99266× |
| Carry the literal stop in an integer register | -1.547 ms | -2.429 ms | 1.06295× | 1.05858× | 0.99405× | 1.00262× |
| Return directly from proven long matches | -0.282 ms | -1.760 ms | 1.06663× | 1.06444× | 0.99659× | 0.99489× |
| Combine candidate selection and the prefix bounds check | +7.763 ms | +9.077 ms | 1.07288× | 1.07276× | 1.00399× | 1.00525× |
| Reuse the scan bound for initial long search | -1.918 ms | -1.091 ms | 1.06329× | 1.06403× | 0.99602× | 1.08754× |
| Check the backing length once at scan entry | -0.728 ms | -0.889 ms | 1.06366× | 1.06374× | 0.99453× | 0.99516× |

The packaged replay reproduced the object and worker byte for byte and checked all 899 symbol addresses.

[Full scores and build identities](summary.json) · [Every timing block and stream check](observations.json.gz)

[Replay command](replay.py) · [Replay inputs](native-inputs.tar.gz) · [Replayed hashes](replay-hashes.json) · [Linked text comparison](replay-link-check.json)

[Previous qualified run](../search-return-checks/README.md)

Run the replay with the frozen parent worker and the pinned link inputs.

```sh
python3 -B replay.py "$mech_replay_output" prepared-extents --base "$mech_frozen_parent" --host "$mech_fixture_host" --runtime "$mech_fixture_runtime" --allocator "$mech_allocator"
```
