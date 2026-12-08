# Level 6 M1 append-only predecessor chunks

Each bucket appends positions to four-entry chunks in their original order. The per-position slot identifies the first requested predecessor. An older-chunk link is read when the search leaves a chunk. The batched kernel compares up to four candidates together and charges the original visit budget.

For the byte-offset variant, a position's record points directly to its halfword in the arena. The refill preserves the three-byte history. The bounded variant keeps four 16 KiB input slabs and stores an age in each older-chunk header so that a search can reject an expired link before entering a recycled slab.

The refiller matched the slot layout, populated lanes, links, and short history on 1,966,080 positions per variant. The bounded variant agreed with the original search on 609,560 checked predecessor visits through slab reuse. Every timed probe reproduced the original selected distance, exact width, visit budget, and successor.

## Isolated search timings

Each file contributed six prepared 64 KiB windows. The byte-offset run compared three actors in all six orders. The two-candidate run used four actors and all 24 orders. These timings cover queries with a live indexed suffix after a first match of four through seven bytes.

| File | Linked (ns/query) | Four candidates (ns/query) | Byte offsets (ns/query) | Two-candidate change in its paired run |
| --- | ---: | ---: | ---: | ---: |
| mr | 23.583 | 22.482 | 21.649 | +3.919 ns/query |
| x-ray | 4.474 | 6.730 | 6.601 | +2.704 ns/query |
| mozilla | 24.663 | 16.608 | 15.711 | -1.230 ns/query |
| webster | 17.925 | 15.192 | 14.609 | +10.364 ns/query |
| ooffice | 10.806 | 11.985 | 11.277 | +2.378 ns/query |

## Isolated refill timings

The offset and slab columns use their corresponding linked controls. Each refill wrote a 16 KiB range. The refill includes three-byte history maintenance.

| File | Linked (ns/position) | Byte offsets (ns/position) | Slab control (ns/position) | Bounded slabs (ns/position) |
| --- | ---: | ---: | ---: | ---: |
| mr | 1.305 | 2.341 | 1.300 | 3.435 |
| x-ray | 1.394 | 2.225 | 1.394 | 2.795 |
| mozilla | 1.279 | 1.987 | 1.278 | 2.598 |
| webster | 1.277 | 1.895 | 1.280 | 2.529 |
| ooffice | 1.330 | 2.075 | 1.322 | 2.694 |

## On-demand packet reuse

The census fills a direct-mapped slot only after visiting all four positions. With 4,096 slots and a lookup starting at the first visit, the possible blocked link loads were:

| File | Original visits | Possible link loads avoided |
| --- | ---: | ---: |
| mr | 172,273 | 13,231 (7.68%) |
| x-ray | 6,205 | 66 (1.06%) |
| mozilla | 97,118 | 11,237 (11.57%) |
| webster | 96,001 | 5,030 (5.24%) |
| ooffice | 42,230 | 2,405 (5.70%) |

Re-emitting the archived Cranelift inputs reproduced every measured kernel. The encoder qualification is tracked in the starting comparison.

[Search blocks](offset-probe-comparison.json) · [Pair search blocks](pair-comparison.json) · [Refill blocks](offset-refill-comparison.json) · [Bounded refill checks](slab-comparison.json)

[Reuse census](on-demand-reuse.json) · [Source and exact IR](native-inputs.tar.gz) · [Replay hashes](replays.json) · [Starting qualification](../retained-match-search/README.md)
