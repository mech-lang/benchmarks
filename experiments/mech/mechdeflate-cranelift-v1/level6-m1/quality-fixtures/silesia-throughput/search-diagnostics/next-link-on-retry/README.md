# Level 6 M1 match links and returns

The qualified Mech build was sampled on Mr, X-ray, Mozilla, Webster, and Ooffice. The retry branches, initial word comparison, and lookahead return had many of Mr's samples. [Profile samples and mapped instructions](profiles.json.gz)

A match ending in the first word has a length of at most seven bytes. It checks only the visit budget and next position before retrying.
A stale suffix on a retry returns the previously accepted match directly.
The refused lookahead retry branches directly to the zero-distance result or the remaining score check.
A four-byte minimum checks the low word of the XOR directly on each visit.
The short-input history refill checks the wide load with one overflow-aware bound.

## Full comparison

| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 1.778501 s | 1.785531 s | 1.875882 s | 81/81 | 10/12 |
| Reverse | 1.777407 s | 1.785110 s | 1.875823 s | 81/81 | 10/12 |
| Pooled | 1.777954 s | 1.785321 s | 1.875853 s | 81/81 in both | 10/12 in both |

Pooled Mech time was 0.94781× libdeflate. The matched comparison saved 7.37 ms and improved on the previous qualified time by 7.21 ms.
The remaining gap to 1.068877 s is 0.709077 s.

All 12 Silesia streams matched libdeflate byte for byte at 67,509,984 bytes.
The fixture streams remained 74 identical and 7 smaller.
All 93 outputs passed independent inflation and destination-prefix checks.
The refill bytes matched the previous qualified worker.

The per-file times average the two traversal medians. Ratios use the paired actor-order blocks.

| File | Mech | Paired Mech | libdeflate | Forward ratio | Reverse ratio | Pooled ratio |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| xml | 25.397 ms | 25.464 ms | 29.168 ms | 0.87300× | 0.86934× | 0.87117× |
| reymont | 71.736 ms | 71.851 ms | 81.392 ms | 0.88246× | 0.88039× | 0.88142× |
| webster | 368.857 ms | 371.189 ms | 416.571 ms | 0.88643× | 0.88375× | 0.88509× |
| dickens | 125.411 ms | 126.158 ms | 140.697 ms | 0.89155× | 0.89102× | 0.89128× |
| samba | 145.787 ms | 146.277 ms | 162.953 ms | 0.89366× | 0.89572× | 0.89469× |
| sao | 93.000 ms | 93.366 ms | 102.875 ms | 0.89885× | 0.90674× | 0.90278× |
| osdb | 71.133 ms | 71.412 ms | 78.205 ms | 0.91070× | 0.90866× | 0.90968× |
| nci | 136.025 ms | 136.094 ms | 148.837 ms | 0.91383× | 0.91373× | 0.91378× |
| mozilla | 457.872 ms | 459.532 ms | 464.879 ms | 0.98446× | 0.98433× | 0.98440× |
| ooffice | 71.504 ms | 71.750 ms | 71.990 ms | 0.99358× | 0.99171× | 0.99265× |
| mr | 106.768 ms | 107.341 ms | 99.858 ms | 1.06934× | 1.06880× | 1.06907× |
| x-ray | 104.465 ms | 104.887 ms | 78.428 ms | 1.33224× | 1.33161× | 1.33192× |

## All full comparisons

| Trial | Mech | mozilla forward | mozilla reverse | ooffice forward | ooffice reverse | Fixture wins in both | Silesia wins in both |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shorten the checked wide-read gate for small inputs | 1.777954 s | 0.98446× | 0.98433× | 0.99358× | 0.99171× | 81/81 | 10/12 |
| Shorten partial matches and search exits | 1.779656 s | 0.98678× | 0.98072× | 1.00053× | 0.98970× | 80/81 | 9/12 |
| Check the four-byte minimum with one prefix branch | 1.778198 s | 0.98477× | 0.98499× | 0.99361× | 0.99104× | 81/81 | 10/12 |
| Shorten the small-input gate and issue suffix reads sooner | 1.780807 s | 0.98687× | 0.98726× | 0.99292× | 0.99398× | 81/81 | 10/12 |

## Fixture losses in the full comparisons

| Trial | Fixture | Forward | Reverse | Mech bytes | libdeflate bytes |
| --- | --- | ---: | ---: | ---: | ---: |
| Shorten partial matches and search exits | prefix-natural-8192 | 0.90497× | 1.00314× | 2,373 | 2,373 |

The dispatcher uses the short numeric phase below 33,025 bytes. The linked-text comparison recorded every changed word and checked all symbol addresses for the candidates in this round.

## Seven-file screens

The screens covered mozilla, ooffice, mr, x-ray, osdb, sao, and webster.
Deltas sum the per-file median differences versus paired Mech.

| Trial | Forward delta | Reverse delta | mozilla forward | mozilla reverse | ooffice forward | ooffice reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Load the next link after the visit check in both searches | +5.158 ms | +4.357 ms | 0.99206× | 0.99232× | 0.99980× | 1.00344× |
| Check the four-byte minimum with one prefix branch | -5.956 ms | -6.392 ms | 0.98377× | 0.98510× | 0.99634× | 1.00368× |
| Shorten the small-input gate and issue suffix reads sooner | -4.798 ms | -4.903 ms | 0.98590× | 0.98619× | 0.99048× | 0.99135× |
| Shorten partial matches and search exits | -3.235 ms | -5.606 ms | 0.98666× | 0.98623× | 0.99386× | 0.99364× |

The short-refill screen paired the new guard with the preceding four-byte search build. The 8 KiB fixture took 0.98868× its paired Mech time forward and 0.99654× in reverse.

The isolated short-refill guard changed five instructions of the four-byte search build and preserved all symbol addresses. [Linked code comparison](short-bound-only-link-check.json)

The packaged replay reproduced the object and worker byte for byte and checked all 899 symbol addresses.

[Full scores and build identities](summary.json) · [Every timing block and stream check](observations.json.gz)

[Replay command](replay.py) · [Replay inputs](native-inputs.tar.gz) · [Replayed hashes](replay-hashes.json) · [Linked text comparison](replay-link-check.json)

[Previous qualified run](../retry-search/README.md)

Run the replay with the frozen parent worker and the pinned link inputs.

```sh
python3 -B replay.py "$mech_replay_output" short-bound --base "$mech_frozen_parent" --host "$mech_fixture_host" --runtime "$mech_fixture_runtime" --allocator "$mech_allocator"
```
