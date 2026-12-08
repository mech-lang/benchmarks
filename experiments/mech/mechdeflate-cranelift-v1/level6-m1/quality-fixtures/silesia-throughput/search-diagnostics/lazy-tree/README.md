# Level 6 lazy binary-tree diagnostics on the M1

The C prototypes put a binary-tree match finder behind the Level 6 lazy
parser. The encoder still uses the Level 6 block splitting and DEFLATE
writer. The two dense tree configurations produced smaller output than
pinned libdeflate on every Silesia file, with substantially higher runtime.

| Worker | Mean corpus time | Compressed bytes |
| --- | ---: | ---: |
| Pinned libdeflate | 1.876 s | 67,509,984 |
| 16 search visits, 8 update visits | 6.758 s | 67,366,706 |
| 35 search visits, 35 update visits | 8.675 s | 66,926,624 |

The follow-up varied how much tree work is performed inside a match.
When the recorded root is the source of the match already verified by
the parser, the copy-aware variant can reuse its children without
checking those bytes again. The 16-8 copy-aware variant reproduced all
12 streams from the corresponding dense tree byte for byte. Sparse tree
updates retain a dense head for recent four-byte matches.

| Configuration | Compressed bytes | Same or smaller files vs libdeflate |
| --- | ---: | ---: |
| 16-8 | 67,366,706 | 12/12 |
| 35-35 | 66,926,624 | 12/12 |
| 8-2 | 68,892,322 | 1/12 |
| 16-4 | 67,887,097 | 1/12 |
| 8-2-key16 | 69,197,023 | 0/12 |
| 12-4-key8 | 69,182,092 | 0/12 |
| 16-4-key32 | 68,018,807 | 0/12 |
| 16-8-copy | 67,366,706 | 12/12 |
| 16-8-key16 | 67,955,527 | 5/12 |
| 16-8-key32 | 67,501,894 | 8/12 |
| 16-8-stride2 | 67,462,385 | 9/12 |
| 16-8-stride4 | 68,132,534 | 1/12 |
| 16-6-copy | 67,530,276 | 5/12 |
| 12-8-copy | 67,567,908 | 2/12 |

Every size result verified independent inflation and destination-prefix
preservation. The dense timing run used all six actor orders in each
traversal. Corpus time averages the two sums of per-file medians.

[Per-file sizes, timings and worker pins](summary.json) ·
[Observations and C source patches](observations.json.gz)
