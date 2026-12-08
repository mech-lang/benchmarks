# Level 6 full match before the prefix check

The initial search compares eight bytes at once. A zero difference goes
directly to match extension. A nonzero difference takes the existing
shorter-prefix check and continues with the same match or miss handling.
Both paths use the existing reads, window limits, and predecessor order.

The search passed 1,440 native witness cases, including owner transitions
and independent reference searches. Both the writer and the final
short-input-and-writer object replayed byte for byte. Independent inflation
and destination-prefix checks passed on all 93 streams.

## Four-file screen

Reymont beat libdeflate by 0.23% forward and 0.79% reverse. The sum of the
four medians improved by 5.27 ms forward and 5.00 ms reverse against the
previous short-input-and-direct-append build.

## Full M1 comparison

| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 2.061761 s | 2.072377 s | 1.874357 s | 81/81 | 2/12 |
| Reverse | 2.107913 s | 2.111171 s | 1.912467 s | 80/81 | 2/12 |
| Pooled | 2.084837 s | 2.091774 s | 1.893412 s | 80/81 in both | 2/12 in both |

Reymont and xml won in both directions. The closest remaining losses
were webster and dickens. The absolute file times average the two
traversal medians. Each directional score is the geometric mean of the
paired timing blocks.

| File | Mech | libdeflate | Forward | Reverse | Pooled |
| --- | ---: | ---: | ---: | ---: | ---: |
| xml | 28.290 ms | 29.135 ms | 0.97046× | 0.97067× | 0.97056× |
| reymont | 80.754 ms | 81.119 ms | 0.99639× | 0.99303× | 0.99471× |
| webster | 418.691 ms | 416.351 ms | 1.00772× | 1.00153× | 1.00462× |
| dickens | 141.195 ms | 140.427 ms | 1.00436× | 1.00592× | 1.00514× |

The single reverse fixture loss was `prefix-natural-8192`, at 1.000119×
libdeflate. Mech preserved the 74 identical and seven smaller fixture
streams. The 12 Silesia streams matched libdeflate at 67,509,984 bytes.
The 2.084837 s corpus result saved 6.94 ms against paired Mech. The
qualified pooled result remains 2.070723 s.

[Full scores and medians](summary.json) · [All measurements](observations.json.gz) ·
[Writer replay](replay-writer.py) · [Writer inputs](writer-inputs.tar.gz) ·
[Short-input replay](replay.py) · [Short-input inputs](native-inputs.tar.gz) ·
[Exact object and worker hashes](replay-hashes.json) · [Qualified timing](../match-result-branches/README.md)
