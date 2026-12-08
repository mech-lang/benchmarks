# Level 6 M1 predecessor positions

Each long history slot stores the predecessor's position in a two-epoch ring. A clipped predecessor maps to the slot one window behind the record owner. This yields an expired distance from every query that can reach the record. The short history and hash head order remain unchanged.

The contiguous retry addresses input bytes directly from the stored position. The split version enters the older input segment at most once per query. The 32-bit version keeps absolute input offsets while retaining the 16-bit head tables and the original short history.

The segment comparison checked 3,440,640 indexed positions, 485,488 queries and 1,570,876 candidate visits across its five inputs. Synthetic dense and random inputs cover initial state and reuse of both rings. The probe witness compares the selected distance, first-word width, remaining visit budget and next distance.

## Isolated retry and refill times

The first pair uses retries contained in one input segment. The second pair uses ranges that can cross the segment boundary. The 32-bit column and its gap control come from their dedicated comparison. The last two columns time the grouped refill and its pinned qualified counterpart in the same run.

| File | Same segment, gaps → positions (ns/query) | Across segments, gaps → split (ns/query) | Across segments, gaps → 32-bit (ns/query) | Qualified refill (ns/byte) | Grouped position refill (ns/byte) |
| --- | ---: | ---: | ---: | ---: | ---: |
| mr | 21.775 → 12.635 | 26.862 → 16.186 | 28.645 → 22.245 | 0.969 | 1.155 |
| x-ray | 7.073 → 7.023 | 6.883 → 7.358 | 6.592 → 6.463 | 1.111 | 1.302 |
| mozilla | 21.634 → 13.209 | 20.344 → 12.160 | 19.383 → 18.076 | 0.987 | 1.183 |
| webster | 11.289 → 7.825 | 10.803 → 7.639 | 10.700 → 10.543 | 0.961 | 1.157 |
| ooffice | 12.125 → 8.996 | 12.269 → 8.776 | 11.725 → 12.699 | 1.022 | 1.218 |

## Complete source build

The halfword encoder with a contiguous suffix dispatch took 3.192973 s on Silesia against 2.650402 s for the paired source build and 1.876229 s for libdeflate. It took 20.47% more time than the paired source build. Both Mech builds used the same unweighted Cranelift settings.

Fixture totals were 26.612 ms for the candidate and 26.509 ms for paired Mech. The candidate won 81/81 fixtures and 0/12 Silesia files in both directions. All 93 streams matched the qualified build. Silesia matched all 12 libdeflate streams at 67,509,984 bytes. The fixtures preserved 74 matching and seven smaller streams.

| File | Candidate (ms) | Paired Mech (ms) | libdeflate (ms) |
| --- | ---: | ---: | ---: |
| dickens | 212.448 | 178.458 | 140.484 |
| mozilla | 816.015 | 675.561 | 464.775 |
| mr | 192.230 | 159.270 | 99.673 |
| nci | 262.438 | 227.505 | 148.759 |
| ooffice | 123.291 | 101.076 | 72.066 |
| osdb | 129.150 | 108.637 | 78.414 |
| reymont | 134.415 | 108.329 | 81.614 |
| samba | 271.953 | 224.671 | 162.663 |
| sao | 166.941 | 137.773 | 102.650 |
| webster | 655.210 | 541.467 | 417.290 |
| x-ray | 181.555 | 147.166 | 78.550 |
| xml | 47.325 | 40.488 | 29.290 |

The best qualified Silesia time remains 1.771395 s. The encoder object and linked executable reproduced byte for byte from the archived canonical program. The archived Cranelift inputs also reproduced every measured probe and refill kernel.

[Packed inputs and canonical program](inputs.tar.gz) · [Raw timing blocks and stream checks](observations.json.gz) · [Build hashes and scores](summary.json) · [Starting qualification](../retained-match-search/README.md)
