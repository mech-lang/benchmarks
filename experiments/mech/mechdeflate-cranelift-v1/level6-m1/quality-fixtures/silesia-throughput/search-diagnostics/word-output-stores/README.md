# Level 6 history refills and output writes

A profiling host sampled the same emitted Mech parser used by the
qualified position worker. Linked instructions matched the frozen
parser at every instruction without a relocation. Independent
inflation confirmed all 12 streams. On the four closest files, the
profile identified repeated checks in an outlined history refill.
It also found consecutive byte writes in the output loops.

The refill variant uses the existing guarded direct refill when the
requested position fits in a complete interior group. The admission
checks the row lengths, input extent, position, and target. The
original entry has already checked unique row ownership. Epoch
boundaries and other cases can reach the original outlined path.

| File | Outlined refill samples before | After |
| --- | ---: | ---: |
| xml | 174 / 981 | 0 / 676 |
| dickens | 143 / 1,515 | 0 / 721 |
| reymont | 85 / 621 | 0 / 689 |
| webster | 265 / 1,643 | 0 / 1,376 |

[Original profiles](profile.json.gz) · [Original profile sources and observations](profile-inputs.tar.gz) ·
[Refill profiles](refill-profile.json.gz) · [Refill profile sources and observations](refill-profile-inputs.tar.gz)

## Four-file screen

The store variant replaces eight adjacent byte writes with a single
unaligned little-endian write. The compiler matched eight instruction
groups with a single path through each group. The emitted witness
checked 7,381 writes and 10,292 bounds rejections. The qualification
uses the refill variant.

| Build | Mech | Paired Mech | libdeflate | Change vs paired Mech |
| --- | ---: | ---: | ---: | ---: |
| Wide output stores | 0.782354 s | 0.783191 s | 0.692290 s | -0.11% |
| Direct history refill | 0.786529 s | 0.810924 s | 0.719903 s | -3.01% |

Both screens timed dickens, reymont, webster, and xml in all six actor
orders, forward and reverse. Both candidates independently inflated
all 81 fixture streams and all 12 Silesia streams and preserved their
bytes and prefixes.

## Full M1 results

The direct refill saved 72.85 ms
(3.11%) against the paired worker.
The previous qualified absolute time was 2.327600 s.
This run used the same fixture suite and pinned libdeflate and measured
all six actor orders in both directions.

| Traversal | Mech | Paired Mech | libdeflate | Mech / libdeflate |
| --- | ---: | ---: | ---: | ---: |
| Forward | 2.293200 s | 2.366019 s | 1.926873 s | 1.190× |
| Reverse | 2.240852 s | 2.313739 s | 1.876214 s | 1.194× |
| Pooled | 2.267026 s | 2.339879 s | 1.901544 s | 1.192× |

The candidate won **81/81 fixtures in each direction** across three
cycles and kept all 74 matching and seven smaller streams. The
paired worker won 80/81 in each direction, with
prefix-natural-1048576 above parity. All 12 Silesia files matched
libdeflate byte for byte at **67,509,984 bytes** in total.
Both Mech workers won 0/12 Silesia timings in each direction.

Per-file times average the two traversal medians.

| File | Paired Mech | Mech | libdeflate | Mech / libdeflate |
| --- | ---: | ---: | ---: | ---: |
| xml | 33.378 ms | 30.931 ms | 29.229 ms | 1.058× |
| dickens | 159.176 ms | 155.924 ms | 143.093 ms | 1.090× |
| reymont | 93.355 ms | 90.820 ms | 82.546 ms | 1.100× |
| nci | 182.616 ms | 166.608 ms | 151.234 ms | 1.102× |
| webster | 477.570 ms | 464.694 ms | 417.699 ms | 1.113× |
| samba | 195.354 ms | 186.678 ms | 165.559 ms | 1.128× |
| osdb | 96.618 ms | 93.434 ms | 79.687 ms | 1.173× |
| sao | 126.964 ms | 125.282 ms | 104.956 ms | 1.194× |
| ooffice | 92.998 ms | 91.518 ms | 73.579 ms | 1.244× |
| mozilla | 608.980 ms | 592.041 ms | 473.627 ms | 1.250× |
| mr | 137.150 ms | 133.555 ms | 101.604 ms | 1.314× |
| x-ray | 135.721 ms | 135.540 ms | 78.730 ms | 1.722× |

[Complete timings and fixture results](summary.json) · [Raw observations and correctness checks](observations.json.gz)

The native replay regenerated the direct refill worker byte for byte.
The original text and 169 linked text addresses passed the linkage checks.

[Replay command](replay.py) · [Native inputs](native-inputs.tar.gz) ·
[Build identities](build-pins.json) · [Replay hashes](replay-hashes.json) ·
[Previous qualification](../position-search/README.md)
