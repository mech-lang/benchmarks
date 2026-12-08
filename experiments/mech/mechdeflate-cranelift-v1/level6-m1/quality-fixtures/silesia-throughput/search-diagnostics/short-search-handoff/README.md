# Level 6 M1 short search handoffs

Three-byte-only searches reach the match or literal continuation directly using the original prefix test and the admitted distance limit.
When both searches are admitted, the long search reuses the three-byte match decision to set its starting length and distance.
The three-byte ring base and position are computed independently.

## Full comparison

| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 1.916446 s | 1.929150 s | 1.876848 s | 81/81 | 8/12 |
| Reverse | 1.914781 s | 1.929522 s | 1.875169 s | 81/81 | 8/12 |
| Pooled | 1.915613 s | 1.929336 s | 1.876008 s | 81/81 in both | 8/12 in both |

Pooled Mech time was 1.02111× libdeflate. The matched comparison saved 13.72 ms and improved on the previous qualified time by 14.64 ms.
The remaining gap to 1.068877 s is 0.846736 s.

All 12 Silesia streams matched libdeflate byte for byte at 67,509,984 bytes.
The fixture streams remained 74 identical and 7 smaller.
All 93 outputs passed independent inflation and destination-prefix checks.
The refill bytes matched the previous qualified worker.

The per-file times average the two traversal medians. Ratios use the paired actor-order blocks.

| File | Mech | Paired Mech | libdeflate | Forward ratio | Reverse ratio | Pooled ratio |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| xml | 26.802 ms | 26.840 ms | 29.222 ms | 0.91768× | 0.91743× | 0.91755× |
| webster | 394.511 ms | 395.284 ms | 417.190 ms | 0.94430× | 0.94700× | 0.94565× |
| reymont | 77.134 ms | 77.216 ms | 81.074 ms | 0.95116× | 0.95070× | 0.95093× |
| dickens | 134.178 ms | 134.390 ms | 140.445 ms | 0.95742× | 0.95338× | 0.95540× |
| nci | 142.753 ms | 142.764 ms | 148.779 ms | 0.96174× | 0.95802× | 0.95988× |
| samba | 156.251 ms | 157.076 ms | 162.556 ms | 0.96469× | 0.96031× | 0.96250× |
| osdb | 76.656 ms | 78.227 ms | 78.536 ms | 0.97395× | 0.98045× | 0.97719× |
| sao | 102.392 ms | 104.395 ms | 102.992 ms | 0.99218× | 0.99718× | 0.99467× |
| mozilla | 495.958 ms | 500.755 ms | 464.897 ms | 1.06722× | 1.06590× | 1.06656× |
| ooffice | 77.712 ms | 78.655 ms | 72.024 ms | 1.08059× | 1.07855× | 1.07957× |
| mr | 115.544 ms | 116.047 ms | 99.747 ms | 1.15880× | 1.15844× | 1.15862× |
| x-ray | 115.722 ms | 117.687 ms | 78.546 ms | 1.47557× | 1.46963× | 1.47260× |

## All full comparisons

| Trial | Mech | sao forward | sao reverse | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | --- | --- |
| Resolve both search routes and compute head addresses independently | 1.915613 s | 0.99218× | 0.99718× | 81/81 and 81/81 | 8/12 and 8/12 |
| Resolve a three-byte-only search directly | 1.924036 s | 1.00798× | 1.00899× | 81/81 and 81/81 | 7/12 and 7/12 |
| Resolve short searches and carry the prefix decision into long search | 1.920816 s | 1.00391× | 1.00531× | 81/81 and 81/81 | 7/12 and 7/12 |
| Resolve both search routes and overlap the head address calculation | 1.911039 s | 0.99263× | 0.99531× | 81/81 and 80/81 | 8/12 and 8/12 |
| Resolve short searches and combine the head-distance bits | 1.916043 s | 0.99748× | 0.99774× | 80/81 and 80/81 | 8/12 and 8/12 |

## Fixture losses in the full comparisons

| Trial | Fixture | Forward | Reverse | Mech bytes | libdeflate bytes |
| --- | --- | ---: | ---: | ---: | ---: |
| Resolve both search routes and overlap the head address calculation | prefix-natural-131072 | 0.98521× | 1.01084× | 37,163 | 37,163 |
| Resolve short searches and combine the head-distance bits | heldout-window-32768 | 1.00391× | 0.94784× | 9,609 | 9,609 |
| Resolve short searches and combine the head-distance bits | prefix-natural-8192 | 0.85158× | 1.01142× | 2,373 | 2,373 |

## Seven-file screens

The screens covered nci, osdb, samba, sao, webster, x-ray, and xml.
Deltas sum the per-file median differences versus paired Mech.

| Trial | Forward delta | Reverse delta | sao forward | sao reverse | osdb forward | osdb reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Resolve both search routes and overlap the head address calculation | -10.926 ms | -10.938 ms | 0.99107× | 0.99133× | 0.97565× | 0.97487× |
| Resolve short searches and combine the head-distance bits | -6.916 ms | -7.871 ms | 1.00199× | 0.99665× | 0.98402× | 0.97837× |
| Resolve short searches and carry the prefix decision into long search | -4.606 ms | -5.474 ms | 1.00471× | 1.00205× | 0.98127× | 0.98310× |
| Resolve a three-byte-only search directly | -2.730 ms | -3.459 ms | 1.01068× | 1.00930× | 0.98910× | 0.98962× |

The packaged replay reproduced the object and worker byte for byte and checked all 899 symbol addresses.

[Full scores and build identities](summary.json) · [Every timing block and stream check](observations.json.gz)

[Replay command](replay.py) · [Replay inputs](native-inputs.tar.gz) · [Replayed hashes](replay-hashes.json) · [Linked text comparison](replay-link-check.json)

[Previous qualified run](../literal-miss-spill/README.md)

Run the replay with the frozen parent worker and the pinned link inputs.

```sh
python3 -B replay.py "$mech_replay_output" parallel-address --base "$mech_frozen_parent" --host "$mech_fixture_host" --runtime "$mech_fixture_runtime" --allocator "$mech_allocator"
```

## Search selection profile of the paired Mech build

The profiling host reproduced the streams for sao, osdb, mozilla, and x-ray. Of 202 Sao samples at the shared input-bounds check, 79 had only the three-byte search admitted, 64 had both searches admitted, and 59 had only the long search admitted.

[Profile sources, identities, and raw samples](search-result-profile.tar.gz)

## Profiles of the four remaining losses

Both profiling workers reproduced the qualified compressed streams. The reference source annotations came from a debug twin with identical executable text.

On mozilla, Mech recorded 340 of 3,017 samples in the match-selection blocks. Libdeflate recorded 747 of 2,835 samples on predecessor-chain advance and exit in its search loop.

[Mech and libdeflate profiling inputs and observations](closest-loss-profiles.tar.gz)
