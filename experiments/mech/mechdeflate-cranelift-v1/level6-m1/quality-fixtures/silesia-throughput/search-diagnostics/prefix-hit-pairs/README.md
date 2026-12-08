# Level 6 separate match length and distance

Both admitted match searches now pass length and distance directly to the parser.
The previous path packed them into one word and later unpacked them.
The checked fallback still passes the packed word to an adapter that unpacks it
before the shared continuation.

The admitted incumbent distance originates from an unsigned 16-bit ring load,
the 32,768 sentinel, or zero. A walk can replace it only with a distance within
32,767 bytes of the current position. Length is below 65 on entry and any
updated length is at most 258. These bounds make the separated values equivalent
to the unpacked word. The transformer requires the exact borrowed-search IR.

## Four-file screen

Dickens, reymont, webster, and xml ran through all six actor orders in each
traversal. All four builds preserved the 81 fixture streams and 12 Silesia
streams after independent inflation and destination-prefix checks.
Each build also checked 499 admissions, 221 fallbacks, and 1,456 predecessor
visits at each search site against the independent walk.

| Change | Candidate | Paired Mech | libdeflate | Candidate / paired Mech |
| --- | ---: | ---: | ---: | ---: |
| Constant short prefix mask | 0.687628 s | 0.685747 s | 0.667662 s | 1.0027× |
| Paired words after a prefix hit | 0.689866 s | 0.685298 s | 0.666848 s | 1.0067× |
| Contiguous 16-byte prefix check | 0.697694 s | 0.686360 s | 0.668038 s | 1.0165× |
| Separate match length and distance | 0.678578 s | 0.685881 s | 0.667079 s | 0.9894× |

## Full M1 comparison

The separate match result saved **24.12 ms** against the paired Mech build.
The previous qualified absolute time was 2.105758 s.
The new result is 1.012830 s above the 1.068877 s target.

| Traversal | Mech | Paired Mech | libdeflate | Mech / libdeflate |
| --- | ---: | ---: | ---: | ---: |
| Forward | 2.081470 s | 2.105567 s | 1.872936 s | 1.1113× |
| Reverse | 2.081945 s | 2.106094 s | 1.874552 s | 1.1106× |
| Pooled | 2.081707 s | 2.105831 s | 1.873744 s | 1.1110× |

Mech won **81/81 fixtures in each direction**, with 74 byte-identical
streams and seven smaller streams. Each traversal used three cycles of all
six actor orders. All 12 Silesia files matched libdeflate at **67,509,984 bytes**.
Mech timed faster on xml in both Silesia traversals.

Per-file times average the two traversal medians. The timing score is the
geometric mean of the paired ratios from the two traversals.

| File | Mech | Paired Mech | libdeflate | Mech / libdeflate paired score |
| --- | ---: | ---: | ---: | ---: |
| xml | 28.590 ms | 28.808 ms | 29.146 ms | 0.9801× |
| reymont | 82.022 ms | 82.827 ms | 81.216 ms | 1.0097× |
| dickens | 143.324 ms | 145.093 ms | 140.568 ms | 1.0191× |
| webster | 424.889 ms | 429.575 ms | 416.019 ms | 1.0212× |
| nci | 153.763 ms | 154.967 ms | 148.540 ms | 1.0350× |
| samba | 170.579 ms | 172.409 ms | 162.613 ms | 1.0472× |
| osdb | 86.644 ms | 87.638 ms | 78.139 ms | 1.1087× |
| sao | 115.840 ms | 117.482 ms | 102.637 ms | 1.1286× |
| mozilla | 542.757 ms | 549.123 ms | 464.617 ms | 1.1669× |
| ooffice | 84.224 ms | 85.509 ms | 72.107 ms | 1.1679× |
| mr | 122.578 ms | 123.953 ms | 99.695 ms | 1.2288× |
| x-ray | 126.497 ms | 128.448 ms | 78.448 ms | 1.6119× |

[Full scores and per-file times](summary.json) · [Raw timing blocks and stream checks](observations.json.gz)

## Rebuild

The measured object and worker were replayed byte for byte. The replay also
verified 995,968 bytes of original machine text and all 64 dispatch bytes at
their qualified addresses.

[Replay script](replay.py) · [Native inputs and exact Cranelift layout settings](native-inputs.tar.gz) ·
[Build identities](build-pins.json) · [Replay hashes](replay-hashes.json) ·
[Replay layout check](replay-anchor-check.json) · [Previous qualification](../borrowed-window-search/README.md)

## Instruction samples

The profiling host reproduced the measured worker’s streams on both files.
The parser instructions matched the production worker except at linker relocations.

| File | Samples | Initial search | Lazy search | History refill |
| --- | ---: | ---: | ---: | ---: |
| reymont | 657 | 36.5% | 14.8% | 6.4% |
| xml | 629 | 28.6% | 8.9% | 15.1% |

[Resolved instruction samples](instruction-profile.json.gz) ·
[Profiling sources and raw recordings](instruction-profile-inputs.tar.gz)
