# Level 6 match search diagnostics on Apple M1

The instrumented libdeflate worker visited **305,560,222** candidates
while trying to extend an existing match on the 12 Silesia files.
Of these, **97.74%** shared the first four bytes, **59.42%** shared
the first five, and **3.34%** extended the current best match.
The diagnostic streams matched the pinned timing worker byte for
byte on every file. [Counts, instrumentation, and hashes](candidate-counts.json.gz)

The timing screens used the [2.975 s size-matched worker](../window-captured-prefix/README.md)
as their reference. The ratios are geometric means of candidate
time divided by that worker's time, measured in the same runs.
Each traversal used all six actor orders per file.

| Candidate | Silesia files screened | Forward | Reverse | Files with larger output |
| --- | ---: | ---: | ---: | ---: |
| Five-byte dictionary check | 3 | 1.315× | 1.315× | 0 |
| Intersect the prefix and suffix chains | 3 | 1.241× | 1.243× | 0 |
| Use prefix ranks during the suffix walk | 3 | 1.571× | 1.569× | 0 |
| Search up to 8 candidates | 7 | 0.853× | 0.914× | 6 |
| Search up to 16 candidates | 7 | 0.911× | 0.910× | 6 |
| Shorter blocks and up to 16 candidates | 7 | 0.937× | 0.934× | 7 |
| Extend the lookahead match backward and search up to 16 candidates | 7 | 0.924× | 0.928× | 6 |

At the 16-candidate limit, the largest size increases were **2.75%**
on xml and **2.17%** on nci. Extending the lookahead match backward
reduced them to **2.46%** and **2.11%**.
[Per-file results](screen-summary.json) · [Raw timings, verification, and source](screen-observations.json.gz)

## Compiler experiment

An isolated Cranelift compiler build emitted read-only loops with
scalar results as native helper functions. Both the frozen and
experimental builds passed 68 tests for a bounded predecessor
walk. In the full Level 6 comparison the experimental worker
preserved all 81 fixture streams and all 12 Silesia streams.
It won 81 fixtures forward and 80 in reverse. The 32,767-byte
window fixture took 0.973× libdeflate's time forward and 1.091×
in reverse. Silesia took 3.861 s for Mech and 2.211 s for libdeflate.
[Timings, hashes, test inputs, and compiler changes](scalar-phase-experiment.json.gz)

## Index layout and query reads

These experiments used the 2.975 s worker as their reference.
Each row uses the same geometric mean of paired observations as
the previous screens.

| Candidate | Silesia files screened | Forward | Reverse | Files with larger output |
| --- | ---: | ---: | ---: | ---: |
| Pack four consecutive predecessor links | 3 | 1.285× | 1.283× | 0 |
| Store each window's bucket positions together | 3 | 1.701× | 1.708× | 0 |
| Copy source windows byte by byte into fixed rows | 3 | 2.301× | 2.300× | 0 |
| Copy source windows in bulk | 3 | 1.130× | 1.145× | 0 |
| Add a fifth-byte presence mask to the existing index | 5 | 1.694× | 1.682× | 0 |
| Fill the fast parser's index at every position | 5 | 0.467× | 0.466× | 5 |
| Fill the fast parser's index and probe without sampling | 5 | 0.474× | 0.473× | 5 |
| Check predecessor distances before reading the query | 5 | 0.995× | 0.985× | 0 |
| Defer the three-byte match check until the long search ends | 5 | 0.999× | 0.998× | 0 |

Filling the fast parser's index at every position still yielded
6.2% to 56.7% more bytes across those five files. The initial
fifth-byte mask variant attempted an eight-byte read at the end
of the input and failed verification. The timed variant uses a
five-byte read in that case and reproduced all five streams.

The query-read change passed both complete suites. In the matched
12-file run it took **2.987 s** against **3.025 s** for the
previous size-matched worker and **1.906 s** for libdeflate.
[Qualified worker and replay](../window-captured-admission/README.md) ·
[Per-file results](window-screen-summary.json) ·
[Timings, verification, sources, and profiles](window-screen-observations.json.gz)

## Follow-up timing screens

The reference for these screens was the 2.962 s worker. Each
ratio compares summed per-file medians from the same traversal.
All five candidates reproduced every screened Silesia stream.
The last four also reproduced all 81 fixture streams in a
separate check.

| Candidate | Silesia files screened | Forward | Reverse |
| --- | ---: | ---: | ---: |
| Reuse the probe's bounds during match extension | 5 | 1.019× | 1.078× |
| Rebase wider bucket heads every 2 GiB | 3 | 1.161× | 1.163× |
| Read the next link with the current candidate's suffix | 3 | 0.982× | 0.995× |
| End the query immediately when the long predecessor is absent | 3 | 1.054× | 0.998× |
| Choose the lazy match before updating parser rows | 3 | 1.005× | 0.987× |

Reading the next link passed both complete suites. The 12-file
matched run measured 3.016 s for that worker, 3.039 s for the
previous worker, and 1.948 s for libdeflate.
[Qualified worker and replay](../window-eager-suffix-link/README.md) ·
[Matched run](window-screen-summary.json)

Requiring two immutable captured rows of different widths before
emitting a scalar-result phase produced the same 128 native phases.
The native object and linked worker were byte-identical to the
2.962 s worker. The timing records identify both actors by that
same worker hash. [Compiler build and raw observations](window-screen-observations.json.gz)

## Bounded suffix checks and on-demand three-byte indexing

The pinned reference visited 305,560,222 candidates across 12
Silesia files. The existing check for an absent suffix predecessor
can exclude 72,051,409 of those visits. Looking at one live suffix
predecessor can exclude another 27,583,097 visits. Looking at two
can exclude another 43,340,028 visits. The instrumented worker
reproduced the pinned libdeflate stream on each file.
[Per-file counts and replay source](suffix-certificate-observations.json.gz)

The Mech implementations preserved the screened streams. Their
ratios below compare summed per-file medians from each traversal
against the 2.947 s worker tested in the same run.

| Candidate | Silesia files screened | Forward | Reverse |
| --- | ---: | ---: | ---: |
| Test up to one suffix predecessor | 7 | 1.008× | 1.009× |
| Test up to two suffix predecessors | 7 | 1.008× | 1.008× |
| Test a suffix predecessor at gaps of 16,384 bytes or more | 6 | 1.015× | 1.015× |
| Refill the three-byte index on demand with wrapped timestamps | 6 | 2.062× | 2.069× |
| Refill on demand with bulk rebasing and fused ready windows | 6 | 1.041× | 1.042× |
| Store absolute predecessor slots for the suffix walk | 6 | 1.151× | 1.149× |
| Raise the lookahead floor for distances below eight | 6 | 1.007× | 1.008× |
| Skip candidates ruled out by a previously matched period | 6 | 1.030× | 1.030× |

Three-byte matches were eligible in 6,192 of 12,942 input pages.
The two refill implementations reproduced all screened streams.
The screen at a 4,096-byte gap ended when the disk filled. The
archive retains the five complete forward records and the last
forward medians printed by the harness.

The overlapping-match rule could rule out 346,462 candidate
visits on the complete corpus, or 0.11% of the tail visits.
The reference prototype that partitioned chains by one bit of
the fifth byte kept the original search depth and reproduced all
12 libdeflate streams. It took 2.346 s against 1.874 s for
the pinned libdeflate worker.

[Summary](suffix-certificate-summary.json) ·
[Timing records, stream checks, and sources](suffix-certificate-observations.json.gz)

## Suffix-first search and retry limits

The suffix-first parser checks up to four suffix predecessors
before retrying with the prefix chain. A limited retry can save
time at the cost of some longer matches. The ratios below use
the same six files against the 2.947 s worker in the same runs.

| Retry policy | Forward | Reverse | Files with larger streams |
| --- | ---: | ---: | ---: |
| Use the original remaining prefix budget | 1.024× | 1.025× | 1 |
| Cap the retry at 12 prefix candidates | 1.009× | 1.009× | 1 |
| Cap the retry at four prefix candidates | 0.965× | 0.965× | 3 |
| Cap the retry at eight and reuse the suffix's lower bound | 0.989× | 0.988× | 1 |

The eight-candidate version with cheaper code-length repeats took
**2.896 s** across all 12 files. The pinned libdeflate worker took
**1.875 s**. Eight streams were smaller, including x-ray by 14
bytes. Four were larger. The increases were 29,068 bytes on mr,
5,093 on osdb, 9,809 on reymont, and 1,970 on sao. The six-file
screen before the header change had produced two extra bytes on
x-ray. [Full-corpus measurements and streams](suffix-certificate-observations.json.gz)

Letting the inexpensive link walk use the original depth and
capping the subsequent byte comparisons took **3.010 s** across
all 12 files. The same four files had larger streams.
[Full-corpus measurements and streams](suffix-certificate-observations.json.gz)

An unscored comparison used one 64 KiB span at the start, middle,
and end of each file. The rule that requires every sample to match
or improve and at least one to improve selected five files. All
five had smaller whole-file streams. The rule passed over three
other size gains and all four losses.
[Sample inputs, verification, and results](suffix-certificate-observations.json.gz)

## Direct match candidates

A Mech trial searched up to four prefix predecessors, then checked
the most recent predecessor at each of three offsets into the input.
It took 2.111 s across the six screened files. The paired size-matched
worker took 1.995 s. All six trial streams were larger.

Two C prototypes tested whether direct five- and eight-byte prefix
tables could replace most of the four-byte chain search. Both retained
the original three-byte table, lazy parser, and writer. They inserted
at every queried position and sampled positions skipped inside matches.
All 12 files were independently inflated and timed in both orders.

| Four-byte visits | Skipped-position stride | Prototype time | Pinned libdeflate time | Timing wins in both orders | Extra bytes | Files with larger streams |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | 4 | 1.720 s | 1.876 s | 9/12 | 1.39% | 12/12 |
| 1 | 8 | 1.473 s | 1.874 s | 11/12 | 3.29% | 12/12 |

[Per-file results](direct-match-trials-summary.json) ·
[Raw timings, stream checks, and trial sources](direct-match-trials-observations.json.gz)

## Ranked chains, wrapped heads, and scalar values

The ranked C prototype split each bucket on one bit of the fifth
byte and stored each node's original search rank. This preserved
the original depth and tie order. All 12 compressed streams were
byte-identical. The prototype took 2.580 s against 1.996 s for the
pinned library in the same run.

The Mech wrapped-head variant used modulo timestamps in the
existing 16-bit head tables. It eliminated periodic rebasing.
The verified streams matched the size-qualified worker on the
six screened files. Their summed medians were 2.298 s forward
and 2.297 s reverse. The paired worker took 1.996 s and 1.995 s.

The direct C search with one four-byte visit and stride eight
also tried the remaining chain when its best match was at most
eight bytes. This reduced the total size deficit from 3.29% to
1.56%, with 11 files still larger. This trial took 2.155 s and
won two files in both orders. Pinned libdeflate took 1.874 s.

Fresh CPU samples of the size-qualified Mech worker on mozilla,
nci, webster, and x-ray grouped 84–92% of encoder samples directly
in the inlined entry body. Several sampled offsets were in the
predecessor and match-extension paths. The compiler proved all
3,869 selected scalar values with at least three uses. The
resulting worker reproduced the four streams. Its summed
medians were 1.7522 s forward and 1.7519 s reverse, against
1.7541 s and 1.7516 s for the paired worker.

[Per-file results](index-and-native-trial-summary.json) ·
[Raw timings, stream checks, compiler settings, and samples](index-and-native-trial-observations.json.gz)

## Adjacent candidates and search state

The exact C prototype keeps two successive members of a hash chain
in each predecessor record. It visited the same candidates in the
same order and reproduced all 12 streams. The total was **1.723 s**
against **1.873 s** for pinned libdeflate, with **11/12 wins** in both
orders. x-ray took approximately 81.3 ms against 78.4 ms.

The four-candidate C prototype preserved all streams of the earlier
four-visit direct lookup. Its mean total in the paired screen was
1.885 s against 1.719 s for the earlier lookup.

The census counted 285,573,944 failed suffix comparisons with
remaining search depth. Of those, 81,394,720 had two live gaps that
fit in eight and seven bits, or **28.50%**. The tagged 16-bit Mech
variant preserved all six screened streams.

| Mech trial | Files screened | Candidate forward | Paired forward | Candidate reverse | Paired reverse |
| --- | ---: | ---: | ---: | ---: | ---: |
| Group two predecessors in the hash bucket | 6 | 2.750 s | 1.994 s | 2.751 s | 1.994 s |
| Pack short gaps into the existing link width | 6 | 3.030 s | 1.994 s | 3.029 s | 1.994 s |
| Carry search depth and distance together | 6 | 2.169 s | 1.994 s | 2.169 s | 1.995 s |
| Reuse the query word for suffix and extension reads | 6 | 2.080 s | 1.994 s | 2.079 s | 1.995 s |

All four Mech trials reproduced every screened stream. Moving the
C direct lookup from an eight-byte key to a sixteen-byte key
removed 52,989 bytes on nci and 16,515 bytes on xml. It added
17,525 bytes across the suite and still exceeded the pinned
library's compressed size on every file. It took 1.765 s versus
1.720 s for the paired eight-byte lookup.

[Per-file results](packed-bucket-trials-summary.json) ·
[Raw timings, stream checks, and trial sources](packed-bucket-trials-observations.json.gz)

## Periodic input and the fast parser

Period-one runs with at least 32 usable positions could move
6,534,344 of Silesia's 211,938,580 index positions to bulk
updates, or 3.08%. At a minimum of 64 positions, period-eight
runs covered 2.57%. Most covered positions were in mozilla,
mr, and samba. The period counts overlap.

The packed C reference could suspend the three-byte index while
the current block's minimum match width was four or more. The
trial restored the live entries on transition back to three.
All 12 streams matched byte for byte. The trial took 1.799 s
against 1.724 s for the paired packed worker.

The older fast Mech parser was rebuilt using the same frozen
compiler and profile as its trial variants. Its 12 streams
reproduced the published fast run byte for byte. The timing
columns below are means of the two traversal totals. Each
candidate was paired with a fresh run of that baseline.

| Mech variant | Candidate | Paired baseline | Compressed bytes | Files smaller than baseline |
| --- | ---: | ---: | ---: | ---: |
| Add an eight-byte dictionary | 1.264 s | 1.062 s | 77,154,334 | 12/12 |
| Retain two recent positions in each four-byte bucket | 1.586 s | 1.062 s | 77,202,749 | 12/12 |
| Use the eight-byte dictionary after a short match | 1.129 s | 1.062 s | 77,581,439 | 12/12 |
| Apply the shared alphabet rule to minimum match length | 1.100 s | 1.062 s | 79,246,859 | 5/12 |

The old parser wrote 79,398,819 bytes. Pinned libdeflate wrote
67,509,984 bytes. Every trial produced larger streams than pinned
libdeflate on all 12 files.

The nci stream from the eight-byte lookup spent 2,427,049 bytes'
worth of bits on match distances, against 1,548,093 for libdeflate.
The trial emitted 1,399,209 matches versus 893,833. On x-ray,
libdeflate emitted 1,122,154 three-byte matches. The Mech fast
path used matches of four bytes or more. Substituting cheaper
literals for all eligible short matches in the existing Huffman
trees would save about 429 bytes on nci and 1,820 bytes on x-ray
for the eight-byte trial.

[Per-file results and token costs](index-mode-and-fast-parser-summary.json) ·
[Raw observations, stream checks, and trial sources](index-mode-and-fast-parser-observations.json.gz)

## Three-byte matches and adjacent match merging

Each row gives the mean of the forward and reverse Silesia timing totals.
The grouped updates were paired with the three-byte-only worker. Each
other trial was paired with the rebuilt fast parser, which reproduced
all 12 streams from the 1.069 s run. Pinned libdeflate was timed in
every run, and the verifier checked all streams and output prefixes.

| Mech variant | Candidate | Paired Mech | libdeflate | Compressed bytes | Files smaller than paired Mech |
| --- | ---: | ---: | ---: | ---: | ---: |
| Separate three- and four-byte dictionaries | 1.324 s | 1.062 s | 1.873 s | 77,645,016 | 6/12 |
| Three-byte dictionary alone on eligible blocks | 1.183 s | 1.062 s | 1.874 s | 78,653,740 | 5/12 |
| Grouped interior updates in the three-byte dictionary | 1.199 s | 1.183 s | 1.874 s | 78,653,740 | 0/12 |
| Two recent positions in the three-byte dictionary | 1.322 s | 1.062 s | 1.875 s | 78,157,248 | 6/12 |
| Three-byte dictionary with one-position lookahead | 1.263 s | 1.063 s | 1.875 s | 78,137,119 | 6/12 |
| Separate dictionaries with four-byte lookahead | 1.319 s | 1.063 s | 1.874 s | 77,450,774 | 10/12 |
| Reuse the most recent match distance | 1.154 s | 1.062 s | 1.874 s | 79,165,912 | 12/12 |
| Merge adjacent matches | 1.112 s | 1.062 s | 1.874 s | 78,084,584 | 12/12 |
| Merge adjacent matches with the eight-byte dictionary | 1.181 s | 1.062 s | 1.874 s | 76,562,181 | 12/12 |

The combined merge and eight-byte lookup saved 2,836,638 bytes
from the older fast build. Each trial still exceeded libdeflate's
compressed size on all 12 files.

On x-ray, the separate dictionaries emitted 1,256,081 three-byte
matches and 103,886 five-byte matches. Libdeflate emitted
1,122,154 and 285,342 respectively. Deferring some three-byte
matches on four-byte lookahead saved another 14,651 bytes on x-ray
and 25,919 bytes on sao. The resulting x-ray stream was 6,108,459
bytes versus libdeflate's 5,998,438.

[Per-file results and x-ray token counts](fast-parser-match-shapes-summary.json) ·
[Raw observations, stream checks, and trial sources](fast-parser-match-shapes-observations.json.gz)

## Split dictionary entries, short literal gaps, and lookahead

The split dictionary entry keeps one position per low bit of the
fourth byte. The short-gap trial lets the later match absorb up to
four literal bytes as well as the preceding match, after checking
that its distance reproduces the whole span. The lookahead checks
the existing four-byte dictionary before taking a match of four
to seven bytes.

| Mech variant | Candidate | Paired Mech | libdeflate | Compressed bytes | Bytes saved from paired Mech |
| --- | ---: | ---: | ---: | ---: | ---: |
| Split the three-byte dictionary entry by the fourth byte's low bit | 1.389 s | 1.184 s | 1.874 s | 78,373,014 | 280,726 |
| Check ahead on short matches | 1.354 s | 1.182 s | 1.874 s | 75,833,568 | 728,613 |
| Merge across short literal gaps | 1.196 s | 1.181 s | 1.874 s | 76,467,117 | 95,064 |
| Add lookahead for distances of 2,048 bytes or more to gap merging | 1.374 s | 1.198 s | 1.874 s | 75,879,056 | 588,061 |

Each screen covered all 12 files in both traversals with all six actor
orders. Every stream inflated to its input. The split dictionary
compared against the three-byte-only worker. The unrestricted
lookahead and gap merge compared against the adjacent-merge worker
with the eight-byte dictionary. The distant lookahead compared
against the gap merge.

Gap merging reduced the compressed size on all 12 files. Its
largest savings were 39,322 bytes on webster and 18,293 on mozilla.
Unrestricted lookahead saved 204,535 bytes on webster and added
2,121 on mr. The distance restriction still added about 176 ms
over its paired worker. Each trial exceeded libdeflate's size
on every file.

The size-matched worker also carried the successor link back
from the suffix walk in a separate six-file screen. It reproduced
all six streams byte for byte. It took 1.966 s forward and 1.963 s
in reverse. The paired size-matched worker took 1.946 s and 1.947 s,
respectively.

[Per-file timing and size results](fast-parser-followups-summary.json) ·
[Raw observations, stream checks, and replay inputs](fast-parser-followups-observations.json.gz)

## Byte-order sampling and dictionary sizes

The byte-order sampler selects positions whose second byte ranks no
higher than either neighbor using the low seven bits of each byte.
The parser and its history refill use the same rule. With the original
block selection, it saved 330,803 bytes, including 300,064 on sao.
Applying the sampler to every large block increased both time and
total compressed size.

| Mech variant | Candidate | Paired Mech | libdeflate | Compressed bytes | Files smaller than paired Mech |
| --- | ---: | ---: | ---: | ---: | ---: |
| Byte-order sampler on existing sampled blocks | 1.216 s | 1.196 s | 1.874 s | 76,136,314 | 4/12 |
| Byte-order sampler on every large block | 1.264 s | 1.217 s | 1.874 s | 77,506,584 | 4/12 |
| 65,536 four-byte slots and 32,768 eight-byte slots | 1.213 s | 1.216 s | 1.875 s | 75,837,524 | 12/12 |
| Extend a sampled match backward by words | 1.220 s | 1.213 s | 1.875 s | 75,837,524 | 0/12 |
| Consult the eight-byte table through length 15 and populate it at long match ends | 1.225 s | 1.213 s | 1.874 s | 75,809,257 | 10/12 |
| Carry only the dictionary and cursor across missed sampled probes | 1.219 s | 1.215 s | 1.874 s | 75,837,524 | 0/12 |
| 131,072 four-byte slots and 65,536 eight-byte slots | 1.219 s | 1.213 s | 1.875 s | 75,685,918 | 12/12 |

The first row compared against the gap merge from the preceding
section. The next two used the first row's worker as their reference.
The last four compared against the 65,536-slot four-byte dictionary.
The table sizes describe the wide parser's dictionaries. The two
larger configurations allocated 768 KiB and 1.5 MiB for those
dictionaries, respectively.

Every trial verified and timed all 12 files in both traversals and
reproduced the input when inflated. The backward-word and sampled-probe
trials preserved their paired worker's streams byte for byte. Each
trial won all 12 timing comparisons in both orders. Each still
exceeded libdeflate's compressed size on all 12 files.

[Per-file timings and sizes](ordered-anchors-summary.json) ·
[Raw observations, stream checks, and trial sources](ordered-anchors-observations.json.gz)

## Match fragmentation and skipped history

Decoding both workers' streams located reference matches that the
fast parser represented with literals or several smaller matches.
On nci, the fast parser used 1,350,357 matches and libdeflate used
893,833. The fast stream split 362,539 of libdeflate's 591,803
matches of at least 16 bytes across multiple match tokens.

| File | Bytes matched by libdeflate and written as Mech literals | Literal bytes in reference matches of 3–7 bytes | Literal bytes whose reference copy starts in a Mech match interior |
| --- | ---: | ---: | ---: |
| nci | 262,621 | 44,350 | 121,669 |
| webster | 1,677,606 | 1,241,455 | 552,962 |
| mozilla | 3,249,812 | 2,966,967 | 639,603 |
| x-ray | 3,611,634 | 3,611,359 | 233,865 |

The interior excludes the first and last two bytes of a Mech match.
The table uses the fast worker with the 131,072-slot
four-byte dictionary. Both workers' stream hashes matched the
recorded timing run. [Token alignment](missed-match-sources.json)

| Mech trial | Candidate | Paired Mech | libdeflate | Compressed bytes | Timing wins in both orders |
| --- | ---: | ---: | ---: | ---: | ---: |
| Merge a preceding span of up to 64 bytes | 1.236 s | 1.220 s | 1.876 s | 75,348,603 | 12/12 |
| Index four-byte keys inside skipped matches at stride eight | 1.238 s | 1.219 s | 1.875 s | 75,351,419 | 12/12 |
| Extend dense matches backward after widening the merge | 1.271 s | 1.237 s | 1.874 s | 74,945,123 | 12/12 |
| Add an exact three-byte dictionary to the backward extension | 1.424 s | 1.271 s | 1.875 s | 74,364,878 | 11/12 |
| Add interior indexing to the wider merge and backward extension | 1.292 s | 1.270 s | 1.874 s | 74,634,373 | 12/12 |
| Use one primary dictionary with four-byte tags on the short route | 1.490 s | 1.423 s | 1.875 s | 75,203,839 | 10/12 |
| Select the dense short route once per block | 1.404 s | 1.423 s | 1.874 s | 74,364,878 | 11/12 |

Wider merging saved 150,685 bytes on nci. Backward extension
reduced size on all 12 files, including webster by 128,477 bytes.
Keeping the wider merge, backward extension, and interior indexing
saved 1,051,545 bytes compared with the preceding fast worker.
It produced 10.55% more bytes than libdeflate.

The separate three-byte dictionary saved 580,245 bytes over the
backward extension. Selecting the short route at the block boundary
preserved all 12 streams byte for byte and saved 19 ms. X-ray
remained the timing loss for those builds. All seven trials verified
all 12 streams with independent inflation.

[Per-file timings and sizes](match-fragmentation-summary.json) ·
[Raw observations, stream checks, and trial sources](match-fragmentation-observations.json.gz)

## History reads, updates, and bit emission

| Mech trial | Candidate | Paired Mech | libdeflate | Compressed bytes | Timing wins in both orders |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fixed-size history for the wide parser | 1.292 s | 1.292 s | 1.875 s | 74,634,373 | 12/12 |
| Read the full query word after a live four-byte hit | 1.315 s | 1.292 s | 1.874 s | 74,634,373 | 12/12 |
| Reuse the four-byte key in the dictionary entry | 1.304 s | 1.293 s | 1.875 s | 74,634,373 | 12/12 |
| Store distance remainder bits in match tokens | 1.296 s | 1.293 s | 1.875 s | 74,634,373 | 12/12 |
| Reuse five overlapping four-byte keys from one word | 1.316 s | 1.293 s | 1.874 s | 74,634,373 | 12/12 |
| Batch dictionary hits and interior updates in pairs | 1.284 s | 1.292 s | 1.874 s | 74,634,373 | 12/12 |
| Omit some eight-byte updates after nearby matches | 1.310 s | 1.293 s | 1.875 s | 74,657,352 | 12/12 |
| Join two four-literal groups when the codes fit | 1.337 s | 1.291 s | 1.875 s | 74,634,373 | 12/12 |
| Batch dictionary hits on the smaller-output short route | 1.401 s | 1.404 s | 1.874 s | 74,364,878 | 11/12 |

The first eight trials used the wider merge, backward extension,
and interior indexing worker as their paired Mech actor. The last
used the worker that selects the dense three-byte route once per block.
The fixed-size history generated 316,144 bytes of native code,
compared with 212,184 for its paired worker.

The batched history trial used one mutable row per pair of stores
and skipped the prior-token check when a match was already too
long to merge. It saved 8.27 ms forward and 8.93 ms in reverse
across the corpus. The fixed history and both batched update
trials reproduced their paired workers' streams on all 81 fixtures,
including the destination prefix checks, and all 12 Silesia files.

[Per-file timings and native code sizes](speed-shape-summary.json) ·
[Raw timing, fixture checks, and sources](speed-shape-observations.json.gz)

## On-demand direct-prefix search in Mech

This Mech parser queries three-, four-, five-, and eight-byte
prefix tables on demand and uses the existing lazy-match rules,
adaptive block splitting, and writer. The initial build with both
mixed-input parsers reachable exceeded the planner's 8,192-block
limit. The five diagnostic workers use the direct search for the
mixed-input path and keep the frozen compiler and build settings.

Each row sums per-file medians and averages the forward and reverse
totals. Both orders covered all 12 Silesia files with all six actor
orders. Independent inflation and destination-prefix checks passed
for every stream. The first two rows pair with the size-matched
worker. The last three pair with the worker that allows a longer
match at the three-byte hit distance.

| Mech variant | Candidate | Paired Mech | libdeflate | Compressed bytes | Extra bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dense three- and four-byte refill | 3.834 s | 2.909 s | 1.875 s | 73,181,526 | 8.40% |
| Allow longer matches at the three-byte hit distance | 3.646 s | 2.910 s | 1.874 s | 69,697,611 | 3.24% |
| Check three-byte matches after the longer prefixes | 3.652 s | 3.647 s | 1.875 s | 69,697,611 | 3.24% |
| Share the extension loop across candidates | 3.773 s | 3.646 s | 1.874 s | 69,697,611 | 3.24% |
| Refill all four tables every eight skipped positions | 3.224 s | 3.646 s | 1.874 s | 71,750,922 | 6.28% |

The initial worker encoded a three-byte match at byte 9 of mozilla
and skipped a longer match at the same distance. The corrected
worker emitted the 91-byte match there. It saved 3,483,915 bytes
across Silesia. Deferring short-match lookup and sharing the
extension loop both reproduced all 12 corrected streams byte for
byte. The shared loop reduced the generated match-seek code on the
vector route from 13,144 bytes to 6,196 bytes and took 3.5% longer
than its paired worker.

The match-seek phase accounted for 522 of 1,498 samples on mozilla
and 642 of 1,535 on x-ray in the corrected worker. Refilling the
tables at stride eight saved 421 ms across the corpus and added
2,053,311 bytes. Libdeflate was faster and smaller on all 12 files
in each trial.

[Per-file medians, ratios, and sizes](reference-direct-parser-summary.json) ·
[Raw observations, build pins, sources, and CPU samples](reference-direct-parser-observations.json.gz) ·
[Size-matched worker](../window-eager-suffix-link/README.md)

## Suffix bounds for lookahead

The prepared index can bound the distance of a match starting one
byte after the current match. When the current match is at least
four bytes long, the lookahead must reproduce the four bytes ending
just beyond it to reach the same length. If those bytes have no
live predecessor, the encoder can
skip the lookahead. Otherwise, the nearest possible distance gives
a minimum length required by the existing lazy-match score. The
bound preserves the first candidate reaching the usual early-exit
length.

The instrumented reference observed 20,733,488 lookaheads. It found
5,348,476 with no predecessor in the prepared suffix index and
another 2,313,727 with no predecessor for the suffix at the raised
length. The reference reproduced all 12 compressed streams. The
census checked the bounds against every original defer decision.

| Mech variant | Candidate | Paired Mech | libdeflate | Forward savings | Reverse savings |
| --- | ---: | ---: | ---: | ---: | ---: |
| Skip lookahead with no live suffix predecessor | 2.892 s | 2.909 s | 1.875 s | 16.6 ms | 17.3 ms |
| Raise the required match length using the nearest suffix distance | 2.880 s | 2.909 s | 1.875 s | 30.6 ms | 29.2 ms |
| Also check the suffix at the raised length | 2.897 s | 2.910 s | 1.874 s | 12.2 ms | 13.8 ms |

All three screens reproduced the size-matched worker's streams on
all 12 files after independent inflation and prefix verification.
The distance-bound worker had the largest paired savings in both
orders. It also passed the complete fixture and size checks.
[Qualified worker and replay](../window-lazy-distance-floor/README.md) ·
[Per-file timings and census counts](lazy-suffix-bounds-summary.json) ·
[Raw observations, source, and build inputs](lazy-suffix-bounds-observations.json.gz)

## Position masks for suffix candidates

A candidate that matches both ends of a proposed copy must occur at
corresponding positions in the prefix and suffix buckets. The masks
record the low bits of preceding positions. Rotating the suffix
mask by the offset between the ends aligns the positions. An empty
intersection rules out the whole chain. A candidate whose bit is
clear can skip the byte comparison and still consume one visit.

The instrumented reference reproduced all 12 Silesia streams. It
counted these opportunities across 305,560,222 suffix visits.
The counts exclude visits already ruled out by the existing check
for an absent suffix predecessor.

| Mask bits | Visits in chains with empty intersections | Candidate byte comparisons excluded |
| ---: | ---: | ---: |
| 16 | 10,394,503 | 94,357,863 |
| 32 | 15,909,031 | 122,543,140 |
| 64 | 23,830,972 | 147,478,099 |

The Mech screens timed all 12 independently verified streams in
both traversals using all six actor orders. All three candidates
reproduced the incumbent and libdeflate streams byte for byte.
Each cell shows the mean of the two sums of per-file medians.

| Mech variant | Candidate | Paired Mech | libdeflate |
| --- | ---: | ---: | ---: |
| 16-bit masks, per-candidate check | 5.260 s | 2.879 s | 1.874 s |
| 8-bit masks and longer-lived stamps, per-candidate check | 3.816 s | 2.879 s | 1.874 s |
| 8-bit masks and longer-lived stamps, whole-chain check | 3.665 s | 2.879 s | 1.874 s |

The 16-bit mask version spent 529 of 1,535 x-ray samples rebasing
its widened history table, compared with 5 of 1,534 samples in the
incumbent. The narrower variants used position stamps that rebase
at 8 MiB intervals. Removing the per-candidate mask test saved
another 151 ms across the corpus. The best position-mask variant
used 786 ms more than its paired Mech worker.

[Per-file results and census](position-residue-summary.json) ·
[Raw observations, sources, and CPU samples](position-residue-observations.json.gz) ·
[Incumbent and its replay](../window-lazy-distance-floor/README.md)

## Reusing the first comparison to measure a match

For a required prefix of at most eight bytes, the encoder compares
one word. A successful comparison carries the number of matching
bytes back with the distance and the remaining search depth.
This lets the extension start after the bytes it has already
compared. The trial uses the incumbent's window index.

On Silesia the candidate took **2.957 s**. The
paired incumbent took **2.880 s** and libdeflate took
**1.875 s**. All 12 streams reproduced the
incumbent and libdeflate streams after independent inflation and
destination-prefix verification. The timing covered both traversal
orders and all six actor orders per file.

[Per-file results](prefix-width-summary.json) ·
[Observations and sources](prefix-width-observations.json.gz)

## Packed predecessor links and suffix addresses

The reference census found 23,549,042 of 37,430,137 suffix walks
started with a best length between four and seven bytes. The
packed-link trials put continuation bytes next to the predecessor
distance so short comparisons can read both in one load.
[Reference census](suffix-certificate-observations.json.gz)

Each row gives the mean of the forward and reverse sums of per-file
medians. All 12 streams passed independent inflation and prefix
verification. The first three Mech screens and the packed C reference
paired with the prior size-qualified worker. The successor check paired
with the independent-address worker. The code-length trial paired with
the earlier four-visit direct-prefix prototype.

| Trial | Candidate | Paired worker | libdeflate | Compressed bytes |
| --- | ---: | ---: | ---: | ---: |
| Mech predecessor with a prefix tag and one continuation byte | 3.368 s | 2.879 s | 1.875 s | 67,509,984 |
| Mech predecessor with four continuation bytes | 3.375 s | 2.879 s | 1.874 s | 67,509,984 |
| Mech forms the two read addresses independently | 2.872 s | 2.879 s | 1.875 s | 67,509,984 |
| Mech checks the successor distance at the end of the visit | 2.892 s | 2.872 s | 1.875 s | 67,509,984 |
| C reference with four continuation bytes | 2.619 s | 2.878 s | 1.875 s | 67,509,984 |
| C direct-prefix prototype with code-length estimates | 1.760 s | 1.720 s | 1.874 s | 68,529,245 |

All rows except the code-length trial reproduced libdeflate's
streams byte for byte. The cost estimate used the preceding block's
Huffman code lengths when deciding whether to defer a match.
It saved bytes on three files against the paired direct-prefix
prototype. Every file remained larger than libdeflate's.

Computing the two read addresses independently had the largest
Mech improvement. It saved 7.2 ms forward and 6.4 ms in reverse.
The worker passed the full fixture and Silesia checks.
[Qualified worker and replay](../window-independent-suffix-address/README.md) ·
[Per-file results](packed-link-screens-summary.json) ·
[Raw observations and sources](packed-link-screens-observations.json.gz)

## Suffix loop distance and word guards

The first change keeps the accumulated predecessor distance between visits and
checks the 32 KiB window at the next loop entry. The second uses the existing
checked four-byte read to test the candidate suffix. Both screens verified all
12 Silesia streams byte for byte and timed all six actor orders per traversal.

| Mech trial | Candidate | Paired Mech | libdeflate | Compressed bytes |
| --- | ---: | ---: | ---: | ---: |
| Check predecessor distance at loop entry | 2.844 s | 2.873 s | 1.874 s | 67,509,984 |
| Use an explicit checked suffix word | 2.827 s | 2.843 s | 1.875 s | 67,509,984 |

The paired savings were 28.6 ms and 16.3 ms. The distance
guard qualified at 2.844 s on Silesia and 81/81 fixtures in
both orders. The explicit word guard finished Silesia in
2.828 s with the same streams, and won 80 fixtures
forward and 81 in reverse. The 16 KiB natural fixture took
1.0433× libdeflate's time forward and
0.9284× in reverse. Both builds reproduced the 81
incumbent fixture streams and rebuilt byte for byte.

[Qualified worker and replay](../window-distance-guard/README.md) ·
[Per-file timings and qualification attempts](suffix-read-screens-summary.json) ·
[Raw timings, source, and build pins](suffix-read-screens-observations.json.gz)

## Four-predecessor packets and suffix checks

Each screen verified independent inflation, destination prefixes, and
byte-identical Silesia output from all three actors on every file. The
timings average the two sums of per-file medians. Each traversal uses
all six actor orders.

| Trial | Candidate | Paired worker | Pinned libdeflate |
| --- | ---: | ---: | ---: |
| Mech two predecessors with halfword history | 3.452 s | 2.843 s | 1.874 s |
| Mech four predecessors with a scalar packed rebase | 5.077 s | 2.844 s | 1.875 s |
| Mech checks the suffix window at query entry | 2.847 s | 2.843 s | 1.875 s |
| C four predecessors | 1.640 s | 1.723 s | 1.875 s |
| C four predecessors with a suffix cutoff | 1.673 s | 1.640 s | 1.874 s |

The C four-predecessor worker paired with the two-predecessor control
and won 11 of 12 files in both orders. It used 82.5 ms less than the
two-predecessor control. The extra cutoff checked whether the indexed
history contained a live occurrence of the required four suffix bytes.
The cutoff can rule out entire older chains. The extra lookup increased total time.

The Mech two-predecessor worker kept its vectorized halfword rebase.
Its packed four-predecessor worker used scalar rebase kernels for the
64-bit history entries. The three Mech candidates paired with the
[2.844 s qualified build](../window-distance-guard/README.md).

A separate C census reused runs of failed comparisons when a later
query had the same prefix, suffix offset, suffix bytes, and chain
position. It saved 175,469 of 305,560,222 candidate
comparisons, or 0.057%.
Every census stream matched pinned libdeflate and independently
inflated to its input.

[Per-file timings and census](packet-suffix-trials-summary.json) ·
[Raw observations, build pins, and source](packet-suffix-trials-observations.json.gz)

## Vector rebasing of packed halfwords

An isolated compiler build recognizes the packed halfword clamp in a
proved pointwise word collection. It emits four unsigned saturating
subtract instructions per vector loop. The scalar tail uses the
original checked operations.

Both compiler builds used the same source snapshot and archived
compiler settings. The scalar compiler reproduced the frozen
four-predecessor native object byte for byte. Both compilers reproduced
the qualified distance-guard native object byte for byte.

The four-predecessor worker finished Silesia in **4.784 s**
with vector rebasing and **5.074 s** with scalar rebasing.
Pinned libdeflate took **1.874 s**. The vector update
saved **289.2 ms**. All 12 streams matched libdeflate and
both Mech workers. The vector build also reproduced every one of the
81 fixture streams from the qualified distance-guard build.

[Timings and code identities](packed-rebase-vector-summary.json) ·
[Raw observations, compiler patch, and native instructions](packed-rebase-vector-observations.json.gz)

## Sampled query entry and suffix bounds

The address samples from the qualified distance-guard build show the
checked query word load at the leading reported offset on mozilla and
x-ray. The leading reported offsets on nci and webster include the
candidate suffix read guard and the end of the predecessor walk.
The sampler groups multiple addresses under a single function count.

Splitting the short-only entry took
2.849 s.
Removing the three-byte prefix veto took
2.904 s.
Both builds matched all 12 libdeflate streams. Their paired Mech
controls took 2.843 s and 2.844 s.
[Probe entry timings and sampled addresses](probe-entry-summary.json) ·
[Raw samples and assembly excerpts](probe-entry-observations.json.gz)

The selected query bound proved two additional unsigned checks on
the guarded source. Its paired time was 2.836 s
against 2.848 s from the same source with the prior
compiler. The qualification measured 2.833 s
and 81/81 in both orders. The source that split off a wider admitted
suffix range took 2.863 s against its
2.843 s paired worker.
[Qualified build and rebuild](../window-suffix-monotone/README.md) ·
[Compiler trials](monotone-window-summary.json) ·
[Raw timings and proof checks](monotone-window-observations.json.gz)

## Combined three-byte and four-byte heads

A C diagnostic groups each four-byte head under its three-byte hash.
The latest position across those lanes supplies the three-byte head.
The four-lane variant at depth 72 wrote 67,336,887 bytes. Ten files
were smaller than or equal in size to pinned libdeflate. OSDB grew
by 14,683 bytes and x-ray
by 1 byte.

The depth-72 variant took 2.624 s against
2.414 s for depth 56 and 1.875 s
for pinned libdeflate. All measured streams independently inflated
to their inputs.
The mixed four-byte selector at depth 72 met the size comparison on
11 files. OSDB grew by 14,156 bytes.
[Size and timing results](combined-heads-summary.json) ·
[Raw observations and reference patches](combined-heads-observations.json.gz)
