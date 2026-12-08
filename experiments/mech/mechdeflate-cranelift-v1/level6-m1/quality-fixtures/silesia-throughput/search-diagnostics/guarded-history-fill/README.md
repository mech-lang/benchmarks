# Guarded Level 6 history fill on Apple M1

The Cranelift diagnostic adds a loop to each of the three prepared
history fills in the captured checked parser. The loop establishes
the readable source span, disjoint history buffers, row lengths,
unique ownership, and the 32 KiB epoch before processing a fill.
It performs the original three- and four-byte dictionary updates
in position order. Calls that fail admission take the original
checked route. Up to three tail positions use that route too.

The emitted scalar and SIMD witnesses agreed with the original
updates on 40,820 positions across 170 admitted cases each.
They also passed 57 rejection cases each, including shared and
overlapping buffers, short rows, short input spans, and epoch wraps.

The five-file screens used dickens, mozilla, nci, webster, and x-ray,
with all six actor orders per traversal. Every worker independently
inflated all 81 fixture streams and 12 Silesia streams and preserved
the destination prefixes. The paired Mech worker was the qualified
build with profile-guided block placement.

| Candidate | Candidate | Paired Mech | libdeflate | Runtime change vs Mech |
| --- | ---: | ---: | ---: | ---: |
| Vector hashes alone | 1.744379 s | 1.712793 s | 1.248898 s | +1.84% |
| Guarded scalar fill | 1.631298 s | 1.712462 s | 1.248814 s | -4.74% |
| Guarded SIMD fill | 1.650837 s | 1.712277 s | 1.248500 s | -3.59% |

[Screen results and first full comparison](summary.json) · [Raw timings and stream checks](observations.json.gz)
· [Emitted witness results](fill-witness.json) · [Native build inputs](native-inputs.tar.gz)

## First full scalar comparison

The scalar fill took 2.447255 s across Silesia.
Paired Mech took 2.561606 s and libdeflate took
1.874180 s. The scalar fill won 81/81 fixtures
forward and 79/81 in reverse. The reverse losses were
`prefix-natural-8192` at 1.0020× libdeflate's time and
`prefix-natural-131072` at 1.0104×. Compressed output was exact.

## Full comparison preserving linked addresses

The second worker puts the guarded parser in 117,504 additional
text bytes and branches to it from the original parser entry.
The link check verified the original address of every one of the
169 Mech text symbols and decoded the branch to the new parser.
The fixture result was 81/81 in both directions. The closest case
was `prefix-natural-8192` in reverse at 0.9923×
libdeflate's time. Mech preserved its seven smaller fixture streams
and all 74 matching fixture streams.

The new worker took 2.597006 s on Silesia.
It saved 178.187 ms
against paired Mech at 2.775193 s. Libdeflate
took 1.981069 s in this comparison.
All 12 streams matched byte for byte at 67,509,984 compressed bytes.
The worker won 0/12 Silesia timings in each direction.
The prior qualified absolute time was 2.562055 s.

The per-file times are the means of the forward and reverse medians,
in milliseconds.

| File | Paired Mech | Guarded Mech | libdeflate | Guarded / libdeflate | Compressed bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| dickens | 177.842 | 172.381 | 145.592 | 1.184× | 3,859,436 |
| mozilla | 748.076 | 655.517 | 485.691 | 1.350× | 18,805,391 |
| mr | 160.187 | 156.087 | 104.120 | 1.499× | 3,648,644 |
| nci | 227.833 | 204.784 | 155.801 | 1.314× | 3,091,741 |
| ooffice | 101.458 | 98.635 | 75.095 | 1.313× | 3,072,378 |
| osdb | 113.486 | 105.484 | 84.447 | 1.249× | 3,660,266 |
| reymont | 110.938 | 106.442 | 85.829 | 1.240× | 1,876,257 |
| samba | 230.277 | 225.155 | 169.384 | 1.329× | 5,337,149 |
| sao | 138.243 | 135.200 | 106.964 | 1.264× | 5,335,405 |
| webster | 570.632 | 549.604 | 450.891 | 1.219× | 12,140,474 |
| x-ray | 153.666 | 149.216 | 85.563 | 1.744× | 5,998,438 |
| xml | 42.554 | 38.502 | 31.691 | 1.215× | 684,405 |
| Total | 2775.193 | 2597.006 | 1981.069 | 1.311× | 67,509,984 |

[Full timing and fixture margins](stable-comparison.json) · [All timing blocks and verified streams](stable-observations.json.gz)
· [Previous qualification](../parser-block-placement/README.md)

The archive regenerated the guarded Cranelift IR and rebuilt the
exact native object and timed worker with the pinned replay tool.
The tool can be rebuilt from the previous qualification's patch
and vendored compiler revision.

[Replay script](replay-stable.py) · [Replay inputs](stable-native-inputs.tar.gz)
· [Build and link pins](stable-pins.json) · [Replay hashes](stable-replay-hashes.json)
