# Counting literals after the match seek

The match seek returns its cursor and selected match. A separate loop
updates the literal frequencies from the range before that cursor.
The minimum-match and block-split decisions observe the frequencies
at the original points in the parser.

The native build reproduced all 81 qualified fixture streams and
destination prefixes. All 12 Silesia streams matched libdeflate at
67,509,984 bytes after independent inflation.

Each traversal timed dickens, mozilla, nci, webster, and x-ray using all
six actor orders. The sum of per-file medians averaged
1.916791 s for the candidate, 1.878381 s for
Mech, and 1.250029 s for libdeflate. The candidate took
1.5334× libdeflate's time and 2.04%
longer than Mech.

[Summary and build pins](summary.json) · [Raw timing blocks and verification](observations.json.gz)
· [Build inputs](sources.tar.gz) · [Builder](build.py)
