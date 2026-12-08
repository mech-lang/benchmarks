# Level 6 match continuation in a complete window

The search carries the predecessor position through a successful
match and resumes at the next live position. The initial visit
uses the bounds established at search entry. Later visits check
the cutoff as they advance. For short matches, the compared
prefix and suffix overlap or touch, so a successful comparison
already proves an improved length.

The wider variant checks the next eight bytes and then extends
the match in 32-byte groups of paired loads. It examines the first
differing byte of the earliest mismatching word. Its final
comparison can overlap bytes already known to match and stays
inside the admitted 258-byte window.

Each emitted witness checked 700 synthetic cases, 38,880 indexed
cases across history wraps, and 27,972 cases covering all match
lengths from zero through 258. Every variant passed independent
inflation and reproduced the 81 fixture streams, 12 Silesia
streams, and all destination prefixes.

## Four-file screen

The screen used dickens, nci, reymont, and xml in all six actor
orders in each traversal. The wide variant was selected for the
complete comparison.

| Search | Mech | Paired Mech | libdeflate | Time change vs paired Mech |
| --- | ---: | ---: | ---: | ---: |
| Position continuation | 0.423639 s | 0.437385 s | 0.399864 s | -3.14% |
| Position continuation and wide extension | 0.423042 s | 0.437713 s | 0.400207 s | -3.35% |
| Position continuation and width before prefix admission | 0.430011 s | 0.437323 s | 0.399915 s | -1.67% |

## Full M1 comparison

The selected worker saved 67.75 ms
against the paired Mech worker (3.04%).
The previous qualified time was 2.267026 s.
Corpus time averages the sums of per-file medians in both directions.

| Traversal | Mech | Paired Mech | libdeflate | Mech / libdeflate |
| --- | ---: | ---: | ---: | ---: |
| Forward | 2.159556 s | 2.228495 s | 1.875493 s | 1.151× |
| Reverse | 2.161917 s | 2.228478 s | 1.876986 s | 1.152× |
| Pooled | 2.160736 s | 2.228486 s | 1.876240 s | 1.152× |

Mech won **81/81 fixtures in both directions** over three cycles
of the six actor orders. It preserved all 74 matching streams and
all seven smaller streams. All 12 Silesia files matched libdeflate
byte for byte at **67,509,984 bytes** in total. Silesia timing wins
were 0/12 in both directions.

Per-file times average the two traversal medians.

| File | Paired Mech | Mech | libdeflate | Mech / libdeflate |
| --- | ---: | ---: | ---: | ---: |
| xml | 30.910 ms | 29.901 ms | 29.262 ms | 1.022× |
| reymont | 89.214 ms | 84.822 ms | 81.191 ms | 1.045× |
| dickens | 153.420 ms | 148.768 ms | 140.681 ms | 1.057× |
| webster | 457.945 ms | 441.520 ms | 416.833 ms | 1.059× |
| nci | 163.980 ms | 159.674 ms | 148.877 ms | 1.073× |
| samba | 183.297 ms | 177.289 ms | 162.872 ms | 1.089× |
| osdb | 91.746 ms | 90.250 ms | 78.415 ms | 1.151× |
| sao | 122.436 ms | 120.177 ms | 102.625 ms | 1.171× |
| ooffice | 89.910 ms | 87.437 ms | 72.282 ms | 1.210× |
| mozilla | 580.239 ms | 562.334 ms | 464.854 ms | 1.210× |
| mr | 131.105 ms | 127.214 ms | 99.873 ms | 1.274× |
| x-ray | 134.285 ms | 131.352 ms | 78.475 ms | 1.674× |

[All timings and fixture margins](summary.json) · [Raw timing blocks and stream checks](observations.json.gz)

## Native replay

The replay regenerated the exact executable and checked the original
parser text and all 169 earlier linked Mech text addresses.

[Replay command](replay.py) · [Native inputs](native-inputs.tar.gz) ·
[Build identities](build-pins.json) · [Replay hashes](replay-hashes.json) ·
[Previous qualification and profile](../word-output-stores/README.md)

## Instruction samples of the selected worker

The profiling host reproduced the selected worker's streams on
xml, reymont, dickens, and webster. It used the same emitted parser
instructions apart from linked relocations.

| File | Samples | Initial and lazy search | History refill |
| --- | ---: | ---: | ---: |
| xml | 657 | 38.1% | 16.4% |
| reymont | 679 | 45.8% | 14.4% |
| dickens | 715 | 43.1% | 13.6% |
| webster | 1,401 | 18.9% | 14.4% |

[Instruction samples and resolved blocks](wide-profile.json.gz) ·
[Profiling sources and recordings](wide-profile-inputs.tar.gz)
