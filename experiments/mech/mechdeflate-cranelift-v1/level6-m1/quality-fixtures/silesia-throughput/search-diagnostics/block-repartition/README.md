# Level 6 Huffman block repartitioning

These C diagnostics reused the parser's existing sequence of matches
and literals. For each parsed block the writer tested one split between
sequences at several positions. It used the complete encoded cost of
both pieces, including the Huffman headers, to select a split.

| Encoder | Silesia bytes | Bytes saved from paired parser | Size passes vs pinned libdeflate |
| --- | ---: | ---: | ---: |
| Four-visit parser, three cuts | 68,388,003 | 58,522 | 0/12 |
| Four-visit parser, seven cuts | 68,371,884 | 74,641 | 0/12 |
| One-visit parser, seven cuts | 69,652,759 | 76,082 | 0/12 |
| Pinned parser, seven cuts | 67,435,356 | 74,628 | 12/12 |

Pinned libdeflate's original size was 67,509,984 bytes.
The best four-visit result was still 861,900
bytes larger. Repartitioning the pinned parser produced smaller streams
on all 12 files. Independent raw DEFLATE inflation and destination
verification passed for all streams. This was a compression-size screen.

[Per-file sizes and worker hashes](summary.json) ·
[Verified streams, build script and patches](observations.json.gz)
