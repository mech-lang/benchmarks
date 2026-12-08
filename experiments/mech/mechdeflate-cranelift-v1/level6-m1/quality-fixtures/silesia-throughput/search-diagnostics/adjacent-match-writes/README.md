# Level 6 M1 paired and overlapping bit output

The paired writer combines two adjacent match fields when the combined width is at most 63 bits. The byte writer emits the complete bytes for each contribution and carries a partial byte. The padded native kernel can store a whole word while advancing its logical output cursor by only the committed bytes.

The first isolated screen uses code contributions from the first four eligible blocks of each file. The second decodes those blocks to input positions, match tokens and codebooks and includes literal packing and match-code generation in its timed loop. All isolated writers reproduce the compressed bytes through the last complete byte, the partial byte and its bit count. Output canaries remain intact.

| File | Word (ns/contribution) | Pair (ns/contribution) | Padded (ns/contribution) | Token word (ns/symbol) | Token padded (ns/symbol) |
| --- | ---: | ---: | ---: | ---: | ---: |
| mr | 1.667 | 2.806 | 1.288 | 2.732 | 2.740 |
| mozilla | 1.353 | 1.632 | 1.271 | 1.727 | 1.947 |
| webster | 1.668 | 2.894 | 1.199 | 2.963 | 2.811 |
| sao | 2.102 | 2.998 | 1.067 | 1.850 | 1.626 |
| x-ray | 1.571 | 1.615 | 1.163 | 1.658 | 1.754 |
| ooffice | 1.756 | 2.988 | 1.053 | 3.439 | 3.026 |

Re-emitting each saved Cranelift kernel reproduced its measured bytes.

## Paired source

Both builds used the same unweighted compiler settings. The candidate used 1.00871× the paired source build's pooled Silesia time.

| Traversal | Candidate | Paired Mech | libdeflate |
| --- | ---: | ---: | ---: |
| forward | 2.708595 s | 2.679446 s | 1.898438 s |
| reverse | 2.689872 s | 2.672395 s | 1.893702 s |
| pooled | 2.699234 s | 2.675921 s | 1.896070 s |

| Silesia file | Candidate (ms) | Paired Mech (ms) | libdeflate (ms) |
| --- | ---: | ---: | ---: |
| dickens | 189.106 | 188.971 | 149.316 |
| mozilla | 697.821 | 690.072 | 475.705 |
| mr | 159.930 | 159.317 | 99.746 |
| nci | 228.846 | 227.242 | 148.632 |
| ooffice | 102.597 | 101.196 | 72.215 |
| osdb | 108.852 | 108.647 | 78.464 |
| reymont | 108.399 | 108.506 | 81.805 |
| samba | 225.820 | 224.598 | 162.500 |
| sao | 138.696 | 137.611 | 102.744 |
| webster | 546.912 | 541.645 | 417.049 |
| x-ray | 151.687 | 147.643 | 78.678 |
| xml | 40.569 | 40.473 | 29.217 |

Mech won 77/81 fixtures and 0/12 Silesia files in both traversals. The 81 fixture streams include 74 byte-identical and seven smaller streams. All 12 Silesia streams matched at 67,509,984 bytes.

## Byte-normalized source

Both builds used the same unweighted compiler settings. The candidate used 1.04929× the paired source build's pooled Silesia time.

| Traversal | Candidate | Paired Mech | libdeflate |
| --- | ---: | ---: | ---: |
| forward | 3.075660 s | 2.933949 s | 2.064895 s |
| reverse | 2.915435 s | 2.775714 s | 1.969666 s |
| pooled | 2.995547 s | 2.854832 s | 2.017281 s |

| Silesia file | Candidate (ms) | Paired Mech (ms) | libdeflate (ms) |
| --- | ---: | ---: | ---: |
| dickens | 203.511 | 201.640 | 154.551 |
| mozilla | 775.997 | 726.896 | 498.434 |
| mr | 171.883 | 167.233 | 104.024 |
| nci | 251.663 | 242.360 | 159.873 |
| ooffice | 114.486 | 108.714 | 77.799 |
| osdb | 123.497 | 117.068 | 84.769 |
| reymont | 120.586 | 116.220 | 87.109 |
| samba | 247.606 | 240.453 | 173.510 |
| sao | 160.274 | 148.659 | 111.384 |
| webster | 612.529 | 583.643 | 449.540 |
| x-ray | 168.536 | 158.548 | 84.838 |
| xml | 44.979 | 43.397 | 31.449 |

Mech won 70/81 fixtures and 0/12 Silesia files in both traversals. The 81 fixture streams include 74 byte-identical and seven smaller streams. All 12 Silesia streams matched at 67,509,984 bytes.

The best qualified Silesia result is 1.771395 s.

[Unrounded measurements and correctness checks](observations.json.gz) · [Summary and binary hashes](summary.json) · [Source, canonical programs and native kernels](inputs.tar.gz)
