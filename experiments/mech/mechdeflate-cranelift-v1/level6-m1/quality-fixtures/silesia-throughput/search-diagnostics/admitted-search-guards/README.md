# Level 6 reuse of match search bounds

The enclosing parser already checks that the starting candidate distance is
below 32,768 and the initial match length is below 65. Each search also has
a fixed positive budget. The borrowed initial and lazy searches now use
these guarantees directly. They still check for a zero starting distance,
position overflow, and a complete 258-byte read window.

The transformer pins the separate-result parser and verifies the two caller
edges and their predicates. The two emitted witnesses reconstructed the caller
domain and exercised 499 admissions, 221 rejected searches, and 1,456 predecessor
visits each. All 93 streams and destination prefixes passed independent inflation.

## Four-file screen

Dickens, reymont, webster, and xml ran in all six actor orders in each traversal.
The candidate took 0.675217 s pooled. The paired Mech build took
0.679044 s and libdeflate took 0.667543 s.

## Full M1 comparison

The additional change saved 1.28 ms
against the paired build. Webster and dickens improved in both traversals.
Reymont stayed within 0.13 ms of paired Mech and remained the closest Silesia loss.
The total of the per-file medians improved in both traversals.

| Traversal | Mech | Paired Mech | libdeflate | Mech / libdeflate |
| --- | ---: | ---: | ---: | ---: |
| Forward | 2.079453 s | 2.081322 s | 1.874481 s | 1.1093× |
| Reverse | 2.080177 s | 2.080870 s | 1.873687 s | 1.1102× |
| Pooled | 2.079815 s | 2.081096 s | 1.874084 s | 1.1098× |

The 81 fixtures won in each traversal. There are 74 identical streams and
seven smaller ones. The 12 Silesia files matched libdeflate byte for byte
at 67,509,984 bytes. XML won in both traversals.

Per-file times average the traversal medians. The paired score is the geometric
mean of the paired ratios from the two traversals.

| File | Mech | Paired Mech | libdeflate | Mech / libdeflate paired score |
| --- | ---: | ---: | ---: | ---: |
| xml | 28.504 ms | 28.581 ms | 29.130 ms | 0.9781× |
| reymont | 81.958 ms | 81.913 ms | 80.902 ms | 1.0129× |
| webster | 422.253 ms | 424.697 ms | 416.046 ms | 1.0139× |
| dickens | 142.640 ms | 143.297 ms | 140.471 ms | 1.0153× |
| nci | 153.297 ms | 153.727 ms | 148.697 ms | 1.0306× |
| samba | 170.697 ms | 170.448 ms | 162.379 ms | 1.0512× |
| osdb | 86.358 ms | 86.479 ms | 78.224 ms | 1.1015× |
| sao | 115.908 ms | 115.838 ms | 102.812 ms | 1.1279× |
| mozilla | 543.906 ms | 542.754 ms | 464.697 ms | 1.1688× |
| ooffice | 84.326 ms | 84.229 ms | 72.205 ms | 1.1695× |
| mr | 122.786 ms | 122.635 ms | 100.082 ms | 1.2268× |
| x-ray | 127.183 ms | 126.498 ms | 78.438 ms | 1.6208× |

[Full per-direction scores](summary.json) · [Raw timing blocks and stream checks](observations.json.gz)

## Rebuild

The replay recreated the object and executable byte for byte. The link check
verified the same original machine text prefix and dispatch at the pinned addresses.

[Replay script](replay.py) · [Native inputs and exact Cranelift layout settings](native-inputs.tar.gz) ·
[Build identities](build-pins.json) · [Replay hashes](replay-hashes.json) ·
[Replay layout check](replay-anchor-check.json) · [Previous qualification](../prefix-hit-pairs/README.md)
