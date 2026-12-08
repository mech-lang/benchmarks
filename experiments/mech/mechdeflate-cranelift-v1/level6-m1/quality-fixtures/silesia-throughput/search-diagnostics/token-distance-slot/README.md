# Carrying the distance symbol in each match token

The Level 6 parser chooses a distance symbol for each match when
updating the Huffman frequencies. These variants store that symbol
in the spare high bits of the token and use it in the existing
writer. One variant obtains the symbol from the existing table.
The other uses the equivalent leading-zero calculation.

The model checked all valid distances and 196,608 packed tokens.
Both builds preserved the incumbent's 81 fixture streams and all
12 pinned Silesia streams. Independent inflation and destination
prefix verification passed.

| Five-file build | Candidate | Paired Mech | libdeflate | Change vs Mech |
| --- | ---: | ---: | ---: | ---: |
| table-slot | 1.798677 s | 1.788702 s | 1.249906 s | +0.56% |
| calculated-slot | 1.790866 s | 1.789120 s | 1.248832 s | +0.10% |

The paired Mech build used the same qualified source with its
unweighted compiler settings. Each traversal used all six actor
orders.

[Timing summary](summary.json) · [Raw timings and stream checks](observations.json.gz) · [Build inputs](sources.tar.gz) · [Token model](check-token.py)
