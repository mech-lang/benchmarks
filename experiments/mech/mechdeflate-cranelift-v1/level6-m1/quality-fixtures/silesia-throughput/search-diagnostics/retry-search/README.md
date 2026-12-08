# Level 6 M1 match search retries

Mozilla, Ooffice, Mr, and X-ray were sampled on the frozen Mech and libdeflate builds. Initial search and lookahead accounted for 34.3% of Mr's Mech samples. [Profile samples and mapped instructions](profiles.json.gz)

A rejected initial candidate decrements the live budget directly. After checking the next position, the retry skips the old register-copy block.
Lookahead uses the same shorter retry after a failed prefix comparison.
Initial searches use the prepared minimum match length directly from the register used by admission.
The first probe loads the compared word before the next link. Only a full first-word match computes the candidate address for extension.
Lookahead with zero distance bypasses the match-length subtraction.

## Full comparison

| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 1.785345 s | 1.790037 s | 1.874788 s | 81/81 | 10/12 |
| Reverse | 1.784987 s | 1.789920 s | 1.876046 s | 81/81 | 10/12 |
| Pooled | 1.785166 s | 1.789978 s | 1.875417 s | 81/81 in both | 10/12 in both |

Pooled Mech time was 0.95188× libdeflate. The matched comparison saved 4.81 ms and improved on the previous qualified time by 5.45 ms.
The remaining gap to 1.068877 s is 0.716289 s.

All 12 Silesia streams matched libdeflate byte for byte at 67,509,984 bytes.
The fixture streams remained 74 identical and 7 smaller.
All 93 outputs passed independent inflation and destination-prefix checks.
The refill bytes matched the previous qualified worker.

The per-file times average the two traversal medians. Ratios use the paired actor-order blocks.

| File | Mech | Paired Mech | libdeflate | Forward ratio | Reverse ratio | Pooled ratio |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| xml | 25.494 ms | 25.517 ms | 29.216 ms | 0.87406× | 0.87115× | 0.87260× |
| reymont | 71.903 ms | 72.208 ms | 81.113 ms | 0.88638× | 0.88759× | 0.88699× |
| webster | 370.994 ms | 371.203 ms | 416.193 ms | 0.89128× | 0.88718× | 0.88923× |
| dickens | 126.120 ms | 126.377 ms | 140.821 ms | 0.89443× | 0.89468× | 0.89455× |
| samba | 146.148 ms | 146.588 ms | 162.689 ms | 0.89827× | 0.89921× | 0.89874× |
| sao | 93.302 ms | 94.051 ms | 102.692 ms | 0.90836× | 0.90910× | 0.90873× |
| nci | 136.209 ms | 136.504 ms | 148.924 ms | 0.91462× | 0.91432× | 0.91447× |
| osdb | 71.720 ms | 71.618 ms | 78.274 ms | 0.92014× | 0.91283× | 0.91648× |
| mozilla | 459.277 ms | 460.440 ms | 465.179 ms | 0.98750× | 0.98832× | 0.98791× |
| ooffice | 71.826 ms | 72.096 ms | 72.119 ms | 0.99677× | 0.99555× | 0.99616× |
| mr | 107.251 ms | 107.844 ms | 99.705 ms | 1.07723× | 1.07399× | 1.07561× |
| x-ray | 104.922 ms | 105.531 ms | 78.492 ms | 1.33386× | 1.33552× | 1.33469× |

## All full comparisons

| Trial | Mech | mozilla forward | mozilla reverse | ooffice forward | ooffice reverse | Fixture wins in both | Silesia wins in both |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Reject absent lookahead before computing the match difference | 1.785166 s | 0.98750× | 0.98832× | 0.99677× | 0.99555× | 81/81 | 10/12 |
| Shorten initial search and lookahead retries | 1.787990 s | 0.98949× | 0.98711× | 0.99824× | 0.99707× | 81/81 | 10/12 |
| Reuse the prepared minimum match length | 1.786260 s | 0.98666× | 0.98987× | 1.00486× | 0.99818× | 81/81 | 9/12 |
| Load the first candidate word before looking up its next link | 1.786688 s | 0.98949× | 0.98888× | 0.99741× | 0.99684× | 81/81 | 10/12 |

## Seven-file screens

The screens covered mozilla, ooffice, mr, x-ray, osdb, sao, and webster.
Deltas sum the per-file median differences versus paired Mech.

| Trial | Forward delta | Reverse delta | mozilla forward | mozilla reverse | ooffice forward | ooffice reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Reuse the prepared minimum match length | -2.124 ms | -2.953 ms | 0.98683× | 0.98792× | 0.99781× | 0.99861× |
| Reject absent lookahead before computing the match difference | -2.608 ms | -3.465 ms | 0.98837× | 0.98834× | 0.97890× | 0.99574× |
| Load the first candidate word before looking up its next link | -2.072 ms | -2.783 ms | 0.98956× | 0.98823× | 0.99800× | 0.99728× |
| Shorten initial search and lookahead retries | -2.144 ms | -4.052 ms | 0.99030× | 0.98963× | 0.99685× | 0.99603× |

The packaged replay reproduced the object and worker byte for byte and checked all 899 symbol addresses.

[Full scores and build identities](summary.json) · [Every timing block and stream check](observations.json.gz)

[Replay command](replay.py) · [Replay inputs](native-inputs.tar.gz) · [Replayed hashes](replay-hashes.json) · [Linked text comparison](replay-link-check.json)

[Previous qualified run](../skip-match-work/README.md)

Run the replay with the frozen parent worker and the pinned link inputs.

```sh
python3 -B replay.py "$mech_replay_output" distance-first --base "$mech_frozen_parent" --host "$mech_fixture_host" --runtime "$mech_fixture_runtime" --allocator "$mech_allocator"
```
