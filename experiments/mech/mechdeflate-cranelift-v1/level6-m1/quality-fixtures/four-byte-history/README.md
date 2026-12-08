# Four-byte match history on Apple M1

One parser trial removed the three-byte hash table and retained the
four-byte heads and predecessor ring. A second trial also used a
single-byte check at the current best length before extending matches.
Both trials reproduced all 81 stored-span streams. Independent zlib
verification confirmed the prefix, output bytes and end of stream for
each case. Of those 81 streams, 77 matched libdeflate exactly and four
were smaller.

Eight fixtures ran through both traversals with warmups and two cycles
of the 24 balanced worker orders. On the 1 MiB natural case the incumbent
and the four-byte table took 2.091× and 2.014× libdeflate's time. The single-byte
check took 2.218×. The mixed input was inconsistent across traversal
directions for all three Mech workers. None of these trials added
a win to the full fixture result.

[Absolute times and orderings](observations.json.gz) · [All 81 stream hashes](verified.json.gz) · [Build identities](build-pins.json) · [Four-byte table source](long_prefix.mec.gz) · [Boundary byte source](boundary_byte.mec.gz)

A separate trial precomputed the predecessor links before parsing. It
preserved all 81 streams and took 2.154× libdeflate's time on the 1 MiB
natural case. Updating the four-byte table during parsing took 2.028×
in the same run. [Precomputed-link observations](precomputed-links/README.md)
