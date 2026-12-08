# Level 6 M1 literal updates and search entry

The owned literal update keeps the frequency backing and returns with the existing owner.
The cold-copy path and the original error behavior are preserved.
A register records the ownership check across search and is cleared before it can become stale.
When the same ownership and bounds proof is available, the literal path reuses it.
The initial search begins beside selection with the original four-byte limit check.
The successful literal returns to the scan comparison with the original stop already available.

## Full comparison

| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 1.933631 s | 1.943104 s | 1.876335 s | 81/81 | 6/12 |
| Reverse | 1.933156 s | 1.944029 s | 1.874517 s | 81/81 | 7/12 |
| Pooled | 1.933393 s | 1.943566 s | 1.875426 s | 81/81 in both | 6/12 in both |

Pooled Mech time was 1.03091× libdeflate. The matched comparison saved 10.17 ms and improved on the previous qualified time by 10.54 ms.
The remaining gap to 1.068877 s is 0.864516 s.

All 12 Silesia streams matched libdeflate byte for byte at 67,509,984 bytes.
The fixture streams remained 74 identical and 7 smaller.
All 93 outputs passed independent inflation and destination-prefix checks.
The refill bytes matched the previous qualified worker.

The per-file times average the two traversal medians. Ratios use the paired actor-order blocks.

| File | Mech | Paired Mech | libdeflate | Forward ratio | Reverse ratio | Pooled ratio |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| xml | 26.855 ms | 26.898 ms | 29.231 ms | 0.91967× | 0.91310× | 0.91638× |
| webster | 395.443 ms | 395.618 ms | 416.409 ms | 0.94969× | 0.94809× | 0.94889× |
| reymont | 77.317 ms | 77.297 ms | 81.122 ms | 0.95139× | 0.95299× | 0.95219× |
| dickens | 134.274 ms | 134.123 ms | 140.583 ms | 0.95416× | 0.95535× | 0.95475× |
| nci | 143.837 ms | 144.077 ms | 149.014 ms | 0.96569× | 0.96435× | 0.96502× |
| samba | 157.429 ms | 158.855 ms | 162.444 ms | 0.96897× | 0.96899× | 0.96898× |
| osdb | 78.550 ms | 79.886 ms | 78.232 ms | 1.00430× | 0.99910× | 1.00170× |
| sao | 104.595 ms | 106.824 ms | 103.000 ms | 1.01214× | 1.01817× | 1.01515× |
| mozilla | 502.272 ms | 506.784 ms | 464.916 ms | 1.07928× | 1.07982× | 1.07955× |
| ooffice | 78.533 ms | 78.876 ms | 72.141 ms | 1.08768× | 1.07359× | 1.08061× |
| mr | 116.542 ms | 116.312 ms | 99.884 ms | 1.16616× | 1.16532× | 1.16574× |
| x-ray | 117.745 ms | 118.016 ms | 78.448 ms | 1.49999× | 1.50408× | 1.50203× |

## All full comparisons

| Trial | Mech | nci forward | nci reverse | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | --- | --- |
| Carry the validated stop to the next scan | 1.933393 s | 0.96569× | 0.96435× | 81/81 and 81/81 | 6/12 and 7/12 |
| Reuse the head backing and compact selection | 1.935759 s | 0.96428× | 0.96538× | 81/81 and 81/81 | 6/12 and 6/12 |

## Seven-file screens

The screens covered nci, osdb, samba, sao, webster, x-ray, and xml.
Deltas sum the per-file median differences versus paired Mech.

| Trial | Forward delta | Reverse delta | osdb forward | osdb reverse |
| --- | ---: | ---: | ---: | ---: |
| Shorter unique-owner literal update | -2.946 ms | -4.025 ms | 1.01171× | 1.01317× |
| Batch consecutive literals with distant heads | +0.052 ms | +0.610 ms | 1.03948× | 1.03690× |
| Reuse the unique-owner check | -2.348 ms | -3.060 ms | 1.01441× | 1.01539× |
| Reuse ownership and bounds checks | -0.415 ms | -0.474 ms | 1.00804× | 1.00727× |
| Lay out the usual search entry next to selection | -3.872 ms | -3.833 ms | 1.00876× | 1.00756× |
| Carry the validated stop to the next scan | -8.180 ms | -8.550 ms | 1.00455× | 1.00345× |
| Reuse the head backing and compact selection | -4.065 ms | -5.057 ms | 1.00070× | 1.00662× |
| Keep the zero-distance literal on the fallthrough | -4.097 ms | -5.086 ms | 1.00778× | 1.00713× |

The packaged replay reproduced the object and worker byte for byte and checked all 899 symbol addresses.

[Full scores and build identities](summary.json) · [Every timing block and stream check](observations.json.gz)

[Replay command](replay.py) · [Replay inputs](native-inputs.tar.gz) · [Replayed hashes](replay-hashes.json) · [Linked text comparison](replay-link-check.json)

[Previous qualified run](../search-limit-cache/README.md)

Run the replay with the frozen parent worker and the pinned link inputs.

```sh
python3 -B replay.py "$mech_replay_output" carried-scan-stop --base "$mech_frozen_parent" --host "$mech_fixture_host" --runtime "$mech_fixture_runtime" --allocator "$mech_allocator"
```

## Follow-up profiles

The profiling host verified the parser, extension, and refill bytes and reproduced the streams for osdb, sao, x-ray, and mozilla. On osdb the grouped match-selection addresses accounted for 312 of 2,498 samples, followed by 213 at grouped literal-admission addresses. [Raw profiles and build identities](follow-up-profile.tar.gz)
