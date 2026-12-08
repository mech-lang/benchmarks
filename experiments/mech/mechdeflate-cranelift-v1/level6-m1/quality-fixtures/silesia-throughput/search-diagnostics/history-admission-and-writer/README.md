# Level 6 M1 history admission and writer arithmetic

A search with an existing length floor of three must match four bytes before it can accept a candidate. The admission trials bypass the three-byte gap filter at that floor and retain the existing search order and visit budget. The filter can still save work on a long hash collision.
The interleaved source build stores both current-position gaps in a 32-bit word. It retains the original hash head tables. The two history rows use 448 KiB together.
The writer trials eliminate explicit masks on variable shift counts. The larger trial also branches directly on arithmetic overflow and reuses a comparison whose flags were still live.

All trial workers preserved all 81 fixture streams and 12 Silesia streams. The fixtures retained 74 equal and seven smaller streams. Silesia matched libdeflate at 67,509,984 bytes.

The paired screens covered mozilla, mr, ooffice, osdb, sao, webster, and x-ray with all six actor orders in both traversals. The interleaved worker paired with the same unweighted source build. The other rows paired with the qualified worker.

| Trial | Forward delta | Reverse delta | Pooled Mr (ms) | Paired Mr (ms) |
| --- | ---: | ---: | ---: | ---: |
| Skip the short-gap load in both four-byte-minimum searches | +0.589 ms | +3.699 ms | 109.029 | 108.522 |
| Skip the short-gap load in the initial search | +1.025 ms | +1.613 ms | 106.305 | 106.191 |
| Skip the short-gap load in lookahead | +0.567 ms | +0.995 ms | 106.238 | 106.270 |
| Use native shift counts and direct overflow branches | -1.657 ms | -1.663 ms | 106.065 | 106.249 |
| Use native shift counts and a single bit-field extraction | -3.159 ms | -1.039 ms | 106.249 | 106.244 |
| Read the current three- and four-byte gaps from one word | +198.654 ms | +139.267 ms | 185.750 | 165.352 |

## Full comparison

The writer candidate took 1.794894 s. The paired Mech build took 1.799361 s and libdeflate took 1.904085 s. The candidate won 81/81 fixtures and 10/12 Silesia files in both orders.

| File | Mech (ms) | Paired Mech (ms) | libdeflate (ms) | Forward ratio | Reverse ratio |
| --- | ---: | ---: | ---: | ---: | ---: |
| dickens | 134.274 | 137.129 | 150.143 | 0.87993× | 0.89162× |
| mozilla | 456.978 | 457.488 | 467.167 | 0.98015× | 0.97941× |
| mr | 106.002 | 106.115 | 99.801 | 1.06433× | 1.06068× |
| nci | 135.687 | 135.857 | 148.881 | 0.90707× | 0.90662× |
| ooffice | 71.325 | 72.075 | 72.518 | 0.99041× | 0.98273× |
| osdb | 73.379 | 73.295 | 80.962 | 0.90620× | 0.90587× |
| reymont | 74.664 | 74.651 | 84.849 | 0.87757× | 0.87992× |
| samba | 150.268 | 150.520 | 168.480 | 0.89321× | 0.88582× |
| sao | 95.882 | 96.007 | 106.818 | 0.89270× | 0.90198× |
| webster | 368.514 | 368.068 | 416.790 | 0.88554× | 0.90636× |
| x-ray | 102.551 | 102.805 | 78.495 | 1.30944× | 1.30419× |
| xml | 25.371 | 25.349 | 29.182 | 0.87317× | 0.86636× |

The native rewrite receipts reproduced each timed object and worker byte for byte.

[Full timing blocks and stream checks](observations.json.gz) · [Summary and replay hashes](summary.json) · [Native rewrite inputs](native-inputs.tar.gz)

[Interleaved layout witness](interleaved-links/layout-witness.json) · [Interleaved canonical build inputs](interleaved-links/native-inputs.tar.gz) · [Starting qualified run](../retained-match-search/README.md)

The interleaved canonical program also reproduced the timed object and executable byte for byte. [Canonical replay hashes](interleaved-links/replay-hashes.json)
