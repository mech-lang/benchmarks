# Level 6 suffix visits and match merging on Apple M1

The two Mech variants use the existing prepared index. One unrolls
two exact candidate visits. The other admits both suffix reads
together before checking which candidate matches. Both keep visit
order and remaining depth. The model compares 208,252 walks,
including expired predecessors, odd budgets, and invalid suffix
positions. The compiled workers reproduced all 81 qualified fixture
streams and all 12 libdeflate Silesia streams. Independent inflation
and destination-prefix verification passed.
[Walk model](check-walk.py) · [Mech builder](build.py)

A C diagnostic stores the common prefix of each adjacent predecessor
pair, capped at eight bytes. When the query-to-candidate prefix and the adjacent edge
have different lengths, their minimum gives the next capped prefix
length. Equal lengths below the cap require
another comparison. The relative-distance control, cached variant,
and short-only variant reproduced every pinned fixture and Silesia
stream. The cached variant was timed with the earlier C
four-predecessor worker.
[C diagnostic builder](diagnostics/build-diagnostic.py) ·
[Stream verifier](diagnostics/verify-diagnostic.py)

## Timings

The Mech screens use mr, sao, webster, and x-ray. The C cached-prefix
screen also includes dickens. The C match-merging run covers all
12 files and compares with its original shallow parser. Each run
uses six actor orders per traversal. The totals average the two sums
of per-file medians. Qualified Mech measures 2.833 s with
81/81 fixture wins and identical output to libdeflate on Silesia.
[Qualified timings and replay](../../window-suffix-monotone/README.md)

| Candidate | Candidate | Paired worker | Pinned libdeflate | Candidate / libdeflate | Change vs. paired worker |
| --- | ---: | ---: | ---: | ---: | ---: |
| Mech with two unrolled visits | 1.192812 s | 1.059508 s | 0.697467 s | 1.7102× | +12.58% |
| Mech with two admitted suffix reads | 1.143526 s | 1.065879 s | 0.702100 s | 1.6287× | +7.28% |
| C with cached prefix lengths | 1.460032 s | 0.722080 s | 0.845804 s | 1.7262× | +102.20% |
| C with match merging and literal absorption | 2.044828 s | 1.724166 s | 1.880095 s | 1.0876× | +18.60% |

## Compression sizes with a shallow search

The C shallow parser checks at most four four-byte predecessors.
The first rewrite merges adjacent matches across up to four
literals when either match distance reproduces the whole span.
The second can absorb a gap of up to eight literals into one match
and shorten its neighbor, selected with the original block's
estimated Huffman cost. Every replacement checks the source bytes.
The two rewrites together recovered 459,891 bytes of the original
936,541-byte deficit. All 12 files independently inflated and
remained larger than libdeflate.

| File | Shallow parser bytes | With merge | With merge and absorption | libdeflate |
| --- | ---: | ---: | ---: | ---: |
| dickens | 3,919,764 | 3,916,126 | 3,894,968 | 3,859,436 |
| mozilla | 18,927,182 | 18,875,766 | 18,860,578 | 18,805,391 |
| mr | 3,675,811 | 3,675,504 | 3,672,890 | 3,648,644 |
| nci | 3,283,353 | 3,196,398 | 3,191,153 | 3,091,741 |
| ooffice | 3,085,941 | 3,082,838 | 3,081,590 | 3,072,378 |
| osdb | 3,682,077 | 3,681,684 | 3,676,228 | 3,660,266 |
| reymont | 1,930,043 | 1,920,223 | 1,900,840 | 1,876,257 |
| samba | 5,405,649 | 5,374,365 | 5,355,989 | 5,337,149 |
| sao | 5,350,766 | 5,350,668 | 5,346,308 | 5,335,405 |
| webster | 12,459,435 | 12,360,614 | 12,302,679 | 12,140,474 |
| x-ray | 5,998,670 | 5,998,670 | 5,998,658 | 5,998,438 |
| xml | 727,834 | 708,638 | 704,753 | 684,405 |
| Total | 68,446,525 | 68,141,494 | 67,986,634 | 67,509,984 |

[Rewrite builder](diagnostics/build-coalescing.py) ·
[Size verification](diagnostics/verify-coalescing.py) ·
[Timings, sizes, and build pins](summary.json) ·
[All measurements and output checks](observations.json.gz) ·
[Mech source, settings, and canonical artifacts](mech-source.tar.gz)
