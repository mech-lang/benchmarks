# Level 6 M1 match admission and lookahead

Mozilla, ooffice, mr, and x-ray were sampled on the frozen Mech and libdeflate builds. The match admission checks, search return, lookahead score, and gapped insertion pass showed up in the samples. [Profile samples and mapped instructions](profiles.json.gz)

Initial search branches directly on the short-admission flags and the long-distance bit. The no-match path falls through to the literal continuation.
Lookahead checks the match length once, skips matches at the nice length, and derives the adjusted minimum with a saturating subtraction.
A rejected first suffix goes straight to the miss when the initial search has no previous match. Retries use their retained result.
The gapped insertion pass checks the row length once and uses that bound throughout the loop. The original checked loop handles rows outside the guard.

## Full comparison

| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 1.791051 s | 1.861175 s | 1.875993 s | 81/81 | 10/12 |
| Reverse | 1.790183 s | 1.862662 s | 1.875770 s | 81/81 | 9/12 |
| Pooled | 1.790617 s | 1.861918 s | 1.875881 s | 81/81 in both | 9/12 in both |

Pooled Mech time was 0.95455× libdeflate. The matched comparison saved 71.30 ms and improved on the previous qualified time by 70.81 ms.
The remaining gap to 1.068877 s is 0.721740 s.

All 12 Silesia streams matched libdeflate byte for byte at 67,509,984 bytes.
The fixture streams remained 74 identical and 7 smaller.
All 93 outputs passed independent inflation and destination-prefix checks.
The refill bytes matched the previous qualified worker.

The per-file times average the two traversal medians. Ratios use the paired actor-order blocks.

| File | Mech | Paired Mech | libdeflate | Forward ratio | Reverse ratio | Pooled ratio |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| xml | 25.493 ms | 26.207 ms | 29.192 ms | 0.87103× | 0.87359× | 0.87231× |
| reymont | 72.317 ms | 75.020 ms | 81.556 ms | 0.89526× | 0.88372× | 0.88947× |
| webster | 371.746 ms | 383.796 ms | 416.646 ms | 0.89137× | 0.89350× | 0.89244× |
| dickens | 126.374 ms | 130.380 ms | 140.332 ms | 0.89936× | 0.90175× | 0.90056× |
| samba | 146.534 ms | 152.465 ms | 162.721 ms | 0.90224× | 0.89922× | 0.90073× |
| osdb | 71.541 ms | 74.463 ms | 78.205 ms | 0.91491× | 0.91476× | 0.91484× |
| sao | 94.056 ms | 99.180 ms | 102.628 ms | 0.91742× | 0.91581× | 0.91662× |
| nci | 136.558 ms | 139.726 ms | 148.858 ms | 0.91716× | 0.91673× | 0.91695× |
| mozilla | 460.666 ms | 482.346 ms | 465.378 ms | 0.99209× | 0.98902× | 0.99056× |
| ooffice | 72.063 ms | 75.412 ms | 72.086 ms | 0.99973× | 1.00007× | 0.99990× |
| mr | 107.893 ms | 112.152 ms | 99.724 ms | 1.08081× | 1.07703× | 1.07892× |
| x-ray | 105.376 ms | 110.770 ms | 78.555 ms | 1.34706× | 1.34155× | 1.34430× |

## All full comparisons

| Trial | Mech | mozilla forward | mozilla reverse | ooffice forward | ooffice reverse | Fixture wins in both | Silesia wins in both |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Send a known first suffix rejection directly to the miss | 1.790617 s | 0.99209× | 0.98902× | 0.99973× | 1.00007× | 81/81 | 9/12 |
| Branch directly on the existing distance bit | 1.841173 s | 1.02192× | 1.02084× | 1.02811× | 1.02691× | 81/81 | 8/12 |
| Simplify admission and the minimum length for lookahead | 1.806663 s | 1.00652× | 1.00697× | 1.00587× | 1.01593× | 81/81 | 8/12 |
| Simplify lookahead and guard the sorting row once | 1.797618 s | 0.99445× | 0.99468× | 1.00666× | 1.00546× | 81/81 | 9/12 |
| Use comparison flags directly and fall through on initial misses | 1.791642 s | 1.01318× | 0.98954× | 1.00146× | 0.99840× | 81/81 | 8/12 |
| Compare the first sorting predecessor before the shift loop | 1.790840 s | 0.99087× | 0.98955× | 0.99882× | 1.00019× | 81/81 | 9/12 |

## Seven-file screens

The screens covered mozilla, ooffice, mr, x-ray, osdb, sao, and webster.
Deltas sum the per-file median differences versus paired Mech.

| Trial | Forward delta | Reverse delta | mozilla forward | mozilla reverse | ooffice forward | ooffice reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Use comparison flags directly and fall through on initial misses | -54.972 ms | -53.999 ms | 0.99273× | 0.99125× | 1.00030× | 0.99911× |
| Send a known first suffix rejection directly to the miss | -56.370 ms | -57.680 ms | 0.99064× | 0.98963× | 0.99838× | 1.00733× |
| Advance admitted lookahead with one overflow check | -53.484 ms | -52.847 ms | 0.99357× | 0.98849× | 1.00333× | 1.00031× |
| Branch directly on the existing distance bit | -18.258 ms | -18.302 ms | 1.02118× | 1.02174× | 1.02818× | 1.02811× |
| Skip suffix index setup for a three-byte match | -52.891 ms | -54.480 ms | 0.99202× | 0.99363× | 1.00113× | 1.00143× |
| Simplify admission and the minimum length for lookahead | -41.307 ms | -42.935 ms | 1.00950× | 1.00590× | 1.00589× | 1.00946× |
| Simplify lookahead and guard the sorting row once | -48.214 ms | -47.765 ms | 0.99714× | 0.99603× | 1.00587× | 1.00556× |
| Compare the first sorting predecessor before the shift loop | -55.818 ms | -58.455 ms | 0.98938× | 0.98791× | 0.98712× | 0.99962× |
| Skip scoring when lookahead has no candidate | -41.349 ms | -41.839 ms | 1.00401× | 1.00711× | 1.00961× | 1.00872× |

The packaged replay reproduced the object and worker byte for byte and checked all 899 symbol addresses.

[Full scores and build identities](summary.json) · [Every timing block and stream check](observations.json.gz)

[Replay command](replay.py) · [Replay inputs](native-inputs.tar.gz) · [Replayed hashes](replay-hashes.json) · [Linked text comparison](replay-link-check.json)

[Previous qualified run](../defer-query-loads/README.md)

Run the replay with the frozen parent worker and the pinned link inputs.

```sh
python3 -B replay.py "$mech_replay_output" admission-suffix --base "$mech_frozen_parent" --host "$mech_fixture_host" --runtime "$mech_fixture_runtime" --allocator "$mech_allocator"
```
