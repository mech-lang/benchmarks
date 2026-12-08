# Level 6 word stores and match return comparisons

The base profile identified stack copies at the initial match return and
sequences of byte stores while writing the compressed stream. The output
change replaces eight adjacent byte stores with one little-endian word store
at each of eight sites. The existing capacity and ownership checks precede
the stores. They still guard the same eight bytes at each site.

The word-store witness passed 7,381 writes and 10,292 rejected out-of-bounds
requests with canaries. The linked workers preserved each of the 93 streams
and destination prefixes after independent inflation.

[Resolved instruction samples](instruction-profile.json.gz) ·
[Profiling sources and raw recordings](instruction-profile-inputs.tar.gz)

## Four-file screen

Dickens, reymont, webster, and xml ran in all six actor orders in both traversals.
The two emitted decision variants also passed 3,969 initial and 729 lazy
branch checks at the position, distance, and length boundaries.

| Change | Mech | Paired Mech | libdeflate | Time vs paired Mech |
| --- | ---: | ---: | ---: | ---: |
| Remove two stack copies at the first result | 0.679591 s | 0.675047 s | 0.666634 s | 1.0067× |
| Remove identical block arguments throughout the parser | 0.676890 s | 0.675399 s | 0.671036 s | 1.0022× |
| Branch directly on the match decision | 0.682386 s | 0.675224 s | 0.667109 s | 1.0106× |
| Test match predicates in separate branches | 0.676878 s | 0.675380 s | 0.666867 s | 1.0022× |
| Write eight output bytes together | 0.673666 s | 0.675534 s | 0.667521 s | 0.9972× |

The two-join forwarding variant emitted 119,228 parser bytes and
exceeded the 119,040-byte slot at the frozen dispatch address. Its search
witnesses and native rebuild inputs are included. The two forwarding
variants in the table linked and completed the measurement.

## Full M1 comparison

The word-store build saved 7.77 ms against paired Mech.
The previous qualified absolute time was 2.079815 s.
Mech gained time on webster and dickens. Reymont took 0.052 ms longer
than paired Mech on the mean of the traversal medians.

| Traversal | Mech | Paired Mech | libdeflate | Mech / libdeflate |
| --- | ---: | ---: | ---: | ---: |
| Forward | 2.070373 s | 2.078656 s | 1.875078 s | 1.1042× |
| Reverse | 2.071072 s | 2.078335 s | 1.874573 s | 1.1048× |
| Pooled | 2.070723 s | 2.078496 s | 1.874825 s | 1.1045× |

Mech won 81/81 fixtures in both directions and preserved 74 identical and
seven smaller streams. All 12 Silesia streams matched libdeflate byte for byte
at 67,509,984 bytes. XML won in both traversals.

Per-file times average the traversal medians. The paired score is the geometric
mean of the paired ratios from the two traversals.

| File | Mech | Paired Mech | libdeflate | Mech / libdeflate paired score |
| --- | ---: | ---: | ---: | ---: |
| xml | 28.416 ms | 28.430 ms | 29.306 ms | 0.9671× |
| webster | 420.556 ms | 421.921 ms | 417.052 ms | 1.0104× |
| reymont | 82.115 ms | 82.063 ms | 81.244 ms | 1.0105× |
| dickens | 142.162 ms | 142.457 ms | 140.419 ms | 1.0115× |
| nci | 152.973 ms | 153.191 ms | 148.810 ms | 1.0276× |
| samba | 169.781 ms | 170.454 ms | 162.503 ms | 1.0448× |
| osdb | 85.923 ms | 86.241 ms | 78.170 ms | 1.0995× |
| sao | 115.063 ms | 115.992 ms | 102.611 ms | 1.1222× |
| ooffice | 83.886 ms | 84.266 ms | 72.052 ms | 1.1639× |
| mozilla | 541.119 ms | 543.890 ms | 464.479 ms | 1.1643× |
| mr | 122.505 ms | 122.749 ms | 99.724 ms | 1.2288× |
| x-ray | 126.223 ms | 126.842 ms | 78.454 ms | 1.6123× |

[Full scores and individual medians](summary.json) ·
[Raw timing blocks and stream checks](observations.json.gz)

## Rebuild

The archived word-store build replayed the native object and linked executable
byte for byte. The link check verified the original machine text and dispatch
at the pinned addresses.

[Replay script](replay.py) · [Native inputs and Cranelift layout](native-inputs.tar.gz) ·
[Build identities](build-pins.json) · [Replay hashes](replay-hashes.json) ·
[Replay layout check](replay-anchor-check.json) ·
[Previous qualification](../admitted-search-guards/README.md)

## Profile of the word-store build

The profiling worker reproduced the measured streams on reymont, webster, and
dickens. Four word stores in the writer accounted for 651 of 1,096 sampled
instruction addresses on webster.

[Resolved samples after the change](word-store-profile.json.gz) ·
[Profiling sources and raw recordings after the change](word-store-profile-inputs.tar.gz)
