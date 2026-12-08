# Level 6 M1 fused prepared scan

The full prepared range carries the position, pending match, token count and frequency row in one tail loop. A pending match at the scan boundary enters the existing checked lookahead. The declaration with collection payloads was rejected by the compiler's closed-state requirement. The timed version uses typed row arguments.

The complete candidate took 1.83% more time than the paired Mech build. Both used the same unweighted compiler settings.

| Traversal | Candidate | Paired Mech | libdeflate |
| --- | ---: | ---: | ---: |
| forward | 2.697632 s | 2.651349 s | 1.875901 s |
| reverse | 2.832197 s | 2.779000 s | 1.969405 s |
| pooled | 2.764915 s | 2.715175 s | 1.922653 s |

| Silesia file | Candidate (ms) | Paired Mech (ms) | libdeflate (ms) |
| --- | ---: | ---: | ---: |
| dickens | 184.785 | 185.861 | 146.269 |
| mozilla | 721.736 | 703.703 | 482.454 |
| mr | 162.859 | 162.297 | 101.962 |
| nci | 236.621 | 231.730 | 151.847 |
| ooffice | 104.878 | 102.924 | 73.491 |
| osdb | 115.479 | 110.689 | 80.316 |
| reymont | 110.271 | 110.289 | 82.720 |
| samba | 233.433 | 228.609 | 165.516 |
| sao | 148.240 | 140.552 | 104.992 |
| webster | 555.620 | 550.945 | 425.332 |
| x-ray | 150.212 | 147.183 | 78.483 |
| xml | 40.780 | 40.393 | 29.270 |

Mech won 81/81 fixtures and 0/12 Silesia files in both traversals. The 81 fixture streams include 74 byte-identical and seven smaller streams. All 12 Silesia streams matched at 67,509,984 bytes.

[Raw timing blocks and checks](observations.json.gz) · [Summary and build hashes](summary.json) · [Canonical program and source](inputs.tar.gz)
