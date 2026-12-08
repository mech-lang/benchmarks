# Level 6 M1 search entry

The full-read extent check uses the intended unsigned comparison.
Selection branches on the search-length floor to avoid testing facts it already knows.
Both head reads reuse a single load of the history backing.
Initial and lazy search use arithmetic carry to check whether the coordinate bias fits.

## Full comparison

| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 1.932306 s | 1.930673 s | 1.876325 s | 81/81 | 7/12 |
| Reverse | 1.929264 s | 1.932338 s | 1.873978 s | 81/81 | 7/12 |
| Pooled | 1.930785 s | 1.931506 s | 1.875151 s | 81/81 in both | 7/12 in both |

Pooled Mech time was 1.02967× libdeflate. The matched comparison saved 0.72 ms and improved on the previous qualified time by 2.61 ms.
The remaining gap to 1.068877 s is 0.861908 s.

All 12 Silesia streams matched libdeflate byte for byte at 67,509,984 bytes.
The fixture streams remained 74 identical and 7 smaller.
All 93 outputs passed independent inflation and destination-prefix checks.
The refill bytes matched the previous qualified worker.

The per-file times average the two traversal medians. Ratios use the paired actor-order blocks.

| File | Mech | Paired Mech | libdeflate | Forward ratio | Reverse ratio | Pooled ratio |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| xml | 26.785 ms | 26.790 ms | 29.216 ms | 0.91855× | 0.91724× | 0.91789× |
| reymont | 77.184 ms | 77.295 ms | 81.449 ms | 0.94915× | 0.94579× | 0.94747× |
| webster | 396.265 ms | 394.904 ms | 416.026 ms | 0.95237× | 0.94430× | 0.94833× |
| nci | 142.597 ms | 143.583 ms | 149.009 ms | 0.95913× | 0.95500× | 0.95706× |
| dickens | 134.304 ms | 134.147 ms | 140.244 ms | 0.95760× | 0.95657× | 0.95708× |
| samba | 156.895 ms | 157.236 ms | 162.474 ms | 0.96465× | 0.96600× | 0.96533× |
| osdb | 78.065 ms | 78.346 ms | 78.175 ms | 0.99734× | 0.99771× | 0.99753× |
| sao | 106.114 ms | 105.286 ms | 104.307 ms | 1.01554× | 1.01736× | 1.01645× |
| mozilla | 500.808 ms | 501.543 ms | 464.159 ms | 1.07955× | 1.07699× | 1.07827× |
| ooffice | 78.234 ms | 78.379 ms | 71.945 ms | 1.08756× | 1.09539× | 1.09147× |
| mr | 116.058 ms | 116.251 ms | 99.645 ms | 1.15376× | 1.16501× | 1.15937× |
| x-ray | 117.477 ms | 117.746 ms | 78.504 ms | 1.49777× | 1.49784× | 1.49780× |

## All full comparisons

| Trial | Mech | osdb forward | osdb reverse | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | --- | --- |
| Shorten the initial and lazy extent checks | 1.930785 s | 0.99734× | 0.99771× | 81/81 and 81/81 | 7/12 and 7/12 |
| Split selection at the length floor | 1.930660 s | 1.00200× | 0.99842× | 81/81 and 81/81 | 6/12 and 7/12 |

The selected build won 7/12 in both traversals, including osdb. The quickest measured total was 1.930660 s from split selection at the length floor.

## Seven-file screens

The screens covered nci, osdb, samba, sao, webster, x-ray, and xml.
Deltas sum the per-file median differences versus paired Mech.

| Trial | Forward delta | Reverse delta | osdb forward | osdb reverse |
| --- | ---: | ---: | ---: | ---: |
| Carry the floor to search entry | +2.649 ms | +1.808 ms | 1.00506× | 1.00171× |
| Split selection at the length floor | -1.382 ms | -1.837 ms | 0.99948× | 0.99986× |
| Cache the four-byte scan bound | +1.225 ms | +0.978 ms | 1.00310× | 1.00116× |
| Carry the full-read bound into search | -0.479 ms | +0.273 ms | 1.00077× | 1.00254× |
| Shorten the initial and lazy extent checks | -2.140 ms | -3.355 ms | 0.99774× | 0.99413× |
| Keep the scan floor in a register | -1.495 ms | -1.593 ms | 1.00239× | 1.00286× |

The packaged replay reproduced the object and worker byte for byte and checked all 899 symbol addresses.

[Full scores and build identities](summary.json) · [Every timing block and stream check](observations.json.gz)

[Replay command](replay.py) · [Replay inputs](native-inputs.tar.gz) · [Replayed hashes](replay-hashes.json) · [Linked text comparison](replay-link-check.json)

[Previous qualified run](../literal-loop-state/README.md)

Run the replay with the frozen parent worker and the pinned link inputs.

```sh
python3 -B replay.py "$mech_replay_output" compact-extent --base "$mech_frozen_parent" --host "$mech_fixture_host" --runtime "$mech_fixture_runtime" --allocator "$mech_allocator"
```

## Sao profile

The profiling host reproduced the qualified streams for sao, osdb, mozilla, and x-ray. On sao, match selection accounted for 371 of 2,476 instruction samples.

[Profiling inputs, identities, and raw samples](follow-up-profile.tar.gz)
