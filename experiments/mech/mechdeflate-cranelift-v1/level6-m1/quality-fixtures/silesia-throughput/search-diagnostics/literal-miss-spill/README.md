# Level 6 M1 literal misses

The admitted literal update reuses the saved value across a search miss.
The literal update retains the value in a register.

## Full comparison

| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 1.930193 s | 1.930437 s | 1.873990 s | 81/81 | 7/12 |
| Reverse | 1.930310 s | 1.932163 s | 1.876509 s | 81/81 | 7/12 |
| Pooled | 1.930252 s | 1.931300 s | 1.875250 s | 81/81 in both | 7/12 in both |

Pooled Mech time was 1.02933× libdeflate. The matched comparison saved 1.05 ms and improved on the previous qualified time by 0.53 ms.
The remaining gap to 1.068877 s is 0.861375 s.

All 12 Silesia streams matched libdeflate byte for byte at 67,509,984 bytes.
The fixture streams remained 74 identical and 7 smaller.
All 93 outputs passed independent inflation and destination-prefix checks.
The refill bytes matched the previous qualified worker.

The per-file times average the two traversal medians. Ratios use the paired actor-order blocks.

| File | Mech | Paired Mech | libdeflate | Forward ratio | Reverse ratio | Pooled ratio |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| xml | 26.794 ms | 26.813 ms | 29.263 ms | 0.91709× | 0.91537× | 0.91623× |
| webster | 395.878 ms | 395.758 ms | 416.611 ms | 0.94957× | 0.95154× | 0.95055× |
| reymont | 77.356 ms | 77.314 ms | 81.129 ms | 0.94877× | 0.95428× | 0.95152× |
| dickens | 134.431 ms | 134.544 ms | 140.488 ms | 0.95803× | 0.95569× | 0.95686× |
| nci | 142.865 ms | 142.906 ms | 148.937 ms | 0.96028× | 0.96532× | 0.96280× |
| samba | 157.128 ms | 157.260 ms | 162.644 ms | 0.96590× | 0.96495× | 0.96543× |
| osdb | 78.093 ms | 78.233 ms | 78.160 ms | 0.99950× | 0.99966× | 0.99958× |
| sao | 104.443 ms | 104.439 ms | 102.745 ms | 1.01808× | 1.01632× | 1.01720× |
| mozilla | 501.234 ms | 501.730 ms | 465.187 ms | 1.08168× | 1.07408× | 1.07788× |
| ooffice | 78.503 ms | 78.480 ms | 72.035 ms | 1.09072× | 1.09023× | 1.09047× |
| mr | 116.076 ms | 116.266 ms | 99.679 ms | 1.16476× | 1.16415× | 1.16445× |
| x-ray | 117.452 ms | 117.557 ms | 78.372 ms | 1.49952× | 1.49683× | 1.49818× |

## Seven-file screens

The screens covered nci, osdb, samba, sao, webster, x-ray, and xml.
Deltas sum the per-file median differences versus paired Mech.

| Trial | Forward delta | Reverse delta | sao forward | sao reverse | osdb forward | osdb reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Keep the value in a register across the literal update | -0.645 ms | -1.873 ms | 1.01552× | 1.01230× | 1.00034× | 0.99996× |
| Reuse the saved value on a literal miss | -0.246 ms | -0.311 ms | 1.01776× | 1.01869× | 0.99966× | 0.99755× |

The packaged replay reproduced the object and worker byte for byte and checked all 899 symbol addresses.

[Full scores and build identities](summary.json) · [Every timing block and stream check](observations.json.gz)

[Replay command](replay.py) · [Replay inputs](native-inputs.tar.gz) · [Replayed hashes](replay-hashes.json) · [Linked text comparison](replay-link-check.json)

[Previous qualified run](../search-entry-state/README.md)

Run the replay with the frozen parent worker and the pinned link inputs.

```sh
python3 -B replay.py "$mech_replay_output" direct-update --base "$mech_frozen_parent" --host "$mech_fixture_host" --runtime "$mech_fixture_runtime" --allocator "$mech_allocator"
```
