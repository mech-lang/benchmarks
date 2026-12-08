# Level 6 M1 repeated-byte history fills

A group whose eight input bytes are equal shares one long and one short hash bucket. The first predecessors use the existing heads. Later predecessors in the run have distance one. The refill writes the final head when the run ends. A 16-point sample admits the repeated-byte loop for fills with at least three repeated samples and 1,024 positions.

The independent history witness checks the same gaps and heads on arbitrary prior rows, random inputs, repeated inputs and epoch crossings. The object adds one routine and retargets the existing 3 refill calls. Every existing unrelocated text instruction reproduced after linking. The assembled routine, object and executable replayed byte for byte.

| File | Gate active (of 56) | Qualified (ns/byte) | Gated (ns/byte) |
| --- | ---: | ---: | ---: |
| dickens | 0 | 0.913 | 0.913 |
| mozilla | 22 | 0.870 | 0.847 |
| mr | 55 | 0.930 | 0.839 |
| nci | 0 | 0.799 | 0.804 |
| samba | 12 | 0.875 | 0.870 |
| webster | 0 | 0.885 | 0.888 |
| x-ray | 0 | 1.045 | 1.045 |

In the complete comparison the gated build was +4.089 ms versus its paired Mech build.

| Traversal | Candidate | Paired Mech | libdeflate |
| --- | ---: | ---: | ---: |
| forward | 1.802789 s | 1.799582 s | 1.908624 s |
| reverse | 1.889546 s | 1.884575 s | 2.003421 s |
| pooled | 1.846168 s | 1.842079 s | 1.956022 s |

| Silesia file | Candidate (ms) | Paired Mech (ms) | libdeflate (ms) |
| --- | ---: | ---: | ---: |
| dickens | 129.667 | 129.463 | 146.028 |
| mozilla | 475.814 | 475.081 | 485.260 |
| mr | 109.260 | 110.148 | 103.745 |
| nci | 141.848 | 140.841 | 154.901 |
| ooffice | 74.045 | 74.010 | 74.847 |
| osdb | 73.660 | 73.626 | 82.009 |
| reymont | 74.307 | 74.012 | 84.177 |
| samba | 154.433 | 153.513 | 171.926 |
| sao | 97.984 | 97.860 | 108.974 |
| webster | 382.259 | 380.720 | 432.043 |
| x-ray | 106.515 | 106.543 | 81.811 |
| xml | 26.376 | 26.261 | 30.301 |

Mech won 81/81 fixtures and 10/12 Silesia files in both traversals. The 81 fixture streams include 74 byte-identical and seven smaller streams. All 12 Silesia streams matched at 67,509,984 bytes.

The best qualified Silesia time is 1.771395 s.

[Raw refill and encoder blocks](observations.json.gz) · [Summary and build hashes](summary.json) · [Refill source and binaries](inputs.tar.gz) · [Current build profile](../qualified-phase-cost/README.md)
