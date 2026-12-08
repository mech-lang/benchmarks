# Writing match tokens by index

The parser initializes a row at the same capacity used for its previous
token buffer. Its scalar token count advances on accepted matches. The
writer consumes the indicated prefix, and each block starts with a zero
count and reuses the row. Each match covers at least three input bytes,
and the parser retains its existing per-block limit of 50,000 matches.

The native build reproduced all 81 fixture streams and destination
prefixes, including the seven smaller streams. Independent inflation
verified all 12 Silesia streams, which matched libdeflate at 67,509,984
total bytes.

The screen covered dickens, mozilla, nci, webster, and x-ray with all
six actor orders in each traversal. The averages of the traversal sums
were 1.878383 s for the candidate, 1.877956 s
for paired Mech, and 1.248368 s for libdeflate.
The candidate used 1.5047× libdeflate's time.
Its time changed +0.02% against paired Mech.

[Summary and pins](summary.json) · [Timings and stream checks](observations.json.gz)
· [Build inputs](sources.tar.gz) · [Builder](build.py)
