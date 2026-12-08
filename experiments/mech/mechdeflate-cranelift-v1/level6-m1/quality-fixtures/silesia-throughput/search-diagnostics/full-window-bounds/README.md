# Level 6 M1 match search and history refill

The large-input dispatch establishes the four-byte minimum before entering the parser.
The match searches reuse the history-table pointer and the positioned input address.
Paired writes preserve the four gaps in each refill row while updating the head tables in order.
A proven zero distance takes the literal path directly.
Selection combines the same unsigned tests without reloading the spilled booleans.
Each position writes both heads before computing the gap words.

## Full comparison

| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 1.955172 s | 1.986276 s | 1.873326 s | 81/81 | 6/12 |
| Reverse | 1.955102 s | 1.986533 s | 1.875927 s | 81/81 | 6/12 |
| Pooled | 1.955137 s | 1.986404 s | 1.874626 s | 81/81 in both | 6/12 in both |

Pooled Mech time was 1.04295× libdeflate. The matched comparison saved 31.27 ms and improved on the previous qualified time by 31.94 ms.
The remaining gap to 1.068877 s is 0.886260 s.

All 12 Silesia streams matched libdeflate byte for byte at 67,509,984 bytes.
The fixture streams remained 74 identical and 7 smaller.
All 93 outputs passed independent inflation and destination-prefix checks.
The refill witness matched the sequential model over 528,236 positions in 66 cases.

The per-file times average the two traversal medians. Ratios use the paired actor-order blocks.

| File | Mech | Paired Mech | libdeflate | Forward ratio | Reverse ratio | Pooled ratio |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| xml | 26.894 ms | 27.388 ms | 29.235 ms | 0.92048× | 0.92076× | 0.92062× |
| webster | 396.672 ms | 403.232 ms | 416.532 ms | 0.95230× | 0.95134× | 0.95182× |
| reymont | 77.339 ms | 78.561 ms | 81.118 ms | 0.95400× | 0.95129× | 0.95264× |
| dickens | 134.381 ms | 137.013 ms | 140.342 ms | 0.95942× | 0.95520× | 0.95731× |
| samba | 159.870 ms | 162.367 ms | 162.633 ms | 0.98373× | 0.98559× | 0.98466× |
| nci | 148.404 ms | 151.006 ms | 148.811 ms | 0.99878× | 0.99496× | 0.99687× |
| osdb | 80.015 ms | 81.316 ms | 78.194 ms | 1.02338× | 1.02387× | 1.02362× |
| sao | 106.984 ms | 108.607 ms | 102.788 ms | 1.04152× | 1.04023× | 1.04087× |
| mozilla | 509.436 ms | 517.261 ms | 464.790 ms | 1.09507× | 1.09271× | 1.09389× |
| ooffice | 79.185 ms | 80.370 ms | 71.973 ms | 1.10179× | 1.10274× | 1.10226× |
| mr | 117.569 ms | 119.360 ms | 99.756 ms | 1.17887× | 1.17833× | 1.17860× |
| x-ray | 118.389 ms | 119.923 ms | 78.455 ms | 1.50937× | 1.50507× | 1.50722× |

## All full comparisons

| Trial | Mech | nci forward | nci reverse | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | --- | --- |
| Earlier ordered head updates | 1.955137 s | 0.99878× | 0.99496× | 81/81 and 81/81 | 6/12 and 6/12 |
| Direct literal path for the zero-distance result | 1.960273 s | 1.00511× | 1.00354× | 81/81 and 81/81 | 5/12 and 5/12 |

## Seven-file screens

The screens covered dickens, nci, osdb, reymont, samba, webster, and xml.
Deltas sum the per-file median differences versus paired Mech.

| Trial | Forward delta | Reverse delta | nci forward | nci reverse |
| --- | ---: | ---: | ---: | ---: |
| Repeated minimum-length checks | -1.211 ms | -1.298 ms | 1.01307× | 1.01414× |
| Checked lazy-score arithmetic | +2.400 ms | +1.903 ms | 1.01839× | 1.01676× |
| Scan limit and constant stride | -0.414 ms | -1.060 ms | 1.01339× | 1.01133× |
| History-table pointer reuse | -8.585 ms | -8.481 ms | 1.00694× | 1.00503× |
| History pointer reuse and paired refill writes | -11.267 ms | -11.287 ms | 1.00843× | 1.00672× |
| Already-computed probe addresses | -12.969 ms | -12.819 ms | 1.00304× | 1.00396× |
| Direct literal path for the zero-distance result | -15.214 ms | -15.422 ms | 1.00355× | 1.00199× |
| Shorter match-selection checks | -14.455 ms | -17.340 ms | 1.00112× | 0.99915× |
| Earlier ordered head updates | -17.694 ms | -17.753 ms | 0.99609× | 0.99626× |

The first earlier-head schedule wrote a gap pair before its final insert. The refill witness rejected it before timing. [Witness failure](rejected-refill-witness.log) · [Rejected transform](rejected-refill-transform.json)

The packaged replay reproduced the object and worker byte for byte and checked all 899 symbol addresses.

[Full scores and build identities](summary.json) · [Every timing block and stream check](observations.json.gz)

[Replay command](replay.py) · [Replay inputs](native-inputs.tar.gz) · [Replayed hashes](replay-hashes.json) · [Linked text comparison](replay-link-check.json)

[Previous qualified run](../literal-admission/README.md)

Run the replay with the frozen parent worker and the pinned link inputs.

```sh
python3 -B replay.py "$mech_replay_output" staggered-refill-corrected --base "$mech_frozen_parent" --host "$mech_fixture_host" --runtime "$mech_fixture_runtime" --allocator "$mech_allocator"
```

## Profiles for the closest cases

The profiling host reproduced the qualified streams on osdb, sao, and nci.
It verified the linked parser and refill bytes against the timed build.
The two most sampled addresses on osdb were the match admission's distance
spill and the input-limit reload, at 204 and 159 of 2,493 samples.
[Raw samples and profile build inputs](close-cases-profile.tar.gz)
