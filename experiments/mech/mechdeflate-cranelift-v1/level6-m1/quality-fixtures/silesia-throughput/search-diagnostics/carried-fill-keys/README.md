# Carrying the next group’s hash keys

A four-position history fill already loads enough bytes to compute the
first pair of hash keys for the following group. This variant computes
those keys from the word’s upper half and passes them to the next fill.

The native build reproduced all 81 fixture streams and destination
prefixes. All 12 Silesia streams independently inflated and matched
libdeflate byte for byte at 67,509,984 bytes.

Both traversals timed dickens, mozilla, nci, webster, and x-ray with
all six actor orders. Traversal totals averaged 1.883456 s
for the candidate versus 1.884088 s for Mech and
1.251993 s for libdeflate. The candidate used
1.5044× libdeflate’s time. The change against Mech was -0.034%.

The existing private-write prefetch options emitted an object
byte-identical to the carried-key build.

[Summary and pins](summary.json) · [Timing blocks and stream verification](observations.json.gz)
· [Native build inputs](sources.tar.gz) · [Prefetch object hashes](prefetch-pins.json)
