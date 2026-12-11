# Applying prepared Level 6 groups in the live encoder

The diagnostic gives the full frozen Level 6 encoder the original match groups and their frequency updates when the live floor, position, frontier and phase limit agree. It appends only into uniquely owned token backing. The original phase resumes at the returned position with the updated token length and observation count. Each completed stream matched the frozen reference byte for byte and inflated independently. [Exact identities](bindings.json) · [Packet replay with boundary refusals](packet-check) · [Compiler overlay](initial/diagnostic-compiler.patch.gz)

The first implementation reduced total elapsed time from 3.365290 s to 2.590627 s, or 23.02%. The pinned peer ran in 1.899628 s. The group path applied 9,999,049 tokens in 375,700 successful calls. These are whole diagnostic calls with the same generated encoder under both Mech roles. The corpus was loaded before timing. Group allocation, workers, encoding and joining are inside the grouped timing boundary. [Every observation](initial/observations.json) · [Totals](initial/totals.json)

| Silesia file | Ordinary ms | With groups ms | libdeflate ms | Successful calls |
| --- | ---: | ---: | ---: | ---: |
| x-ray | 216.725 | 119.508 | 78.386 | 27,571 |
| dickens | 227.513 | 147.318 | 141.894 | 30,967 |
| mozilla | 837.516 | 643.259 | 471.399 | 87,292 |
| mr | 217.203 | 145.107 | 100.503 | 24,289 |
| nci | 286.114 | 305.406 | 151.711 | 7,982 |
| ooffice | 121.516 | 83.316 | 73.288 | 15,659 |
| osdb | 128.347 | 110.902 | 78.548 | 19,555 |
| reymont | 149.538 | 100.319 | 82.160 | 16,969 |
| samba | 285.524 | 262.548 | 167.307 | 21,076 |
| sao | 165.383 | 112.406 | 103.267 | 17,479 |
| webster | 678.655 | 510.929 | 421.786 | 103,408 |
| xml | 51.257 | 49.610 | 29.380 | 3,453 |

The phase-entry preflight holds the selected page during the source scan and checks its index before constructing a call packet. Interior-start packets accept an existing token boundary within the group and remove the contributions already tallied by the caller. Bounded subranges can also finish before an earlier scan or token boundary. The recent-floor trial uses the last observed floor for speculation and still requires an exact floor match when consuming a group. The last three runtime variants use a byte-identical generated encoder object. [Preflight](preflight/observations.json) · [Interior start](interior-start/observations.json) · [Recent floor](recent-floor/observations.json) · [Bounded subrange](bounded-subrange/observations.json)

| Diagnostic | Grouped wins | Ordinary s | Grouped s | libdeflate s | Committed tokens |
| --- | ---: | ---: | ---: | ---: | ---: |
| initial | 0/12 | 3.365290 | 2.590627 | 1.899628 | 9,999,049 |
| preflight | 2/12 | 3.189964 | 2.363869 | 1.897768 | 9,936,952 |
| interior start | 5/12 | 3.193429 | 2.202750 | 1.897011 | 11,993,787 |
| recent floor | 5/12 | 3.191920 | 2.296581 | 1.893099 | 11,027,439 |
| bounded subrange | 5/12 | 3.260759 | 2.019262 | 1.919556 | 14,462,974 |

## Matched fixture warmup for the published archives

Each encoder ran one correctness call before its measured call on every fixture. Both archive versions followed that schedule. The Level 6 earlier archive ran first and the Level 12 worker archive ran first. Each case alternated the order of Mech and libdeflate. Level 12 used byte-identical generated objects in the two archives. [Fixture observations](fixtures) · [Earlier archive](../checked-byte-work-reuse) · [Worker archive](../checked-history-workers)

| Level | Earlier wins | Worker archive wins | Earlier total vs peer | Worker total vs peer |
| --- | ---: | ---: | ---: | ---: |
| 6 | 70/81 | 77/81 | 0.5927× | 0.5886× |
| 12 | 76/81 | 74/81 | 0.7186× | 0.7232× |

The group test uses the frozen encoder in the diagnostic driver. The published archive uses the checked history worker path. The recorded compiler and link commands and checksums bind the results to their exact inputs. [Diagnostic replay](replay) · [Current archive evidence](../checked-history-workers)
