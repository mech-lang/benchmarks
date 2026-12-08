# Level 6 M1 predecessor loads and single-suffix checks

The suffix trials reject a retry when the only live occurrence of a distant indexed suffix cannot supply a candidate at or beyond the first unseen distance. The distance threshold is 16,384 bytes. The second layout tests the relevant halfword bits before entering the proof.
The early-load trials borrow a word at the next predecessor while comparing the current one. The admission bound keeps the read within the input even when the next position fails the distance cutoff. Each visited position uses the old budget and order. The lookahead path restores the register value consumed after the search.

Every trial preserved all 93 compressed streams. The 12 Silesia streams matched libdeflate at 67,509,984 bytes. The fixtures retained 74 matching streams and seven smaller streams. Independent inflation and destination-prefix checks passed.

The screen covered mozilla, mr, ooffice, osdb, sao, webster, and x-ray in both traversal orders with six actor orders each. The total difference sums the per-file median differences against the paired qualified worker. Mr's medians average the two traversals. Directional ratios use the paired blocks.

| Trial | Forward difference | Reverse difference | Mr (ms) | Paired Mr (ms) | Mr forward / libdeflate | Mr reverse / libdeflate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Reject a distant sole suffix in a separate branch | +3.580 ms | +2.870 ms | 106.664 | 106.251 | 1.06649× | 1.07103× |
| Admit a distant sole suffix at the existing check | +13.194 ms | +4.303 ms | 110.181 | 110.549 | 1.06519× | 1.06501× |
| Load the next candidate word early in both searches | +9.989 ms | +8.330 ms | 106.880 | 106.544 | 1.07346× | 0.97477× |
| Load the next candidate word early in the initial search | +7.699 ms | +8.103 ms | 107.228 | 106.217 | 1.07700× | 1.07258× |
| Carry the next word in the original initial loop | +4.684 ms | +4.396 ms | 107.125 | 106.224 | 1.07238× | 1.07489× |

Each variant increased the seven-file total in both traversal orders.

## Search coverage in sampled windows

Each file contributed six prepared 64 KiB windows. The model checks first matches of four through seven bytes with a live indexed suffix and a remaining predecessor. Every rejected query agreed with the original walk. The longer-prefix columns count how many of the same visits a 65,536-entry hash index could rule out.

| File | Queries | Original visits | Sole suffix checks | Visits avoided | Five-byte index | Six-byte index |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| mr | 17,260 | 172,273 | 575 | 1,238 | 20,586 | 19,370 |
| x-ray | 2,445 | 6,205 | 572 | 688 | 1,757 | 1,690 |
| mozilla | 8,352 | 97,118 | 1,043 | 5,910 | 8,946 | 7,301 |
| webster | 15,291 | 96,001 | 1,786 | 4,135 | 7,304 | 6,640 |
| ooffice | 6,313 | 42,230 | 1,023 | 3,774 | 8,226 | 3,755 |

Every receipt replayed the measured object and executable byte for byte. The linked check verified the exact instruction changes and all 899 symbol addresses.

[Per-file medians and replay hashes](summary.json) · [All raw timing blocks and stream checks](observations.json.gz) · [Replay](replay.py) · [Starting qualified build](../retained-match-search/README.md)

[Probe and prefix coverage](prefix-coverage.json) · [Coverage driver](coverage.py)
