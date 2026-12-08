# Level 6 match extension and output trials

The coordinate trials use signed candidate positions or query-relative
offsets. Both retain the original window and predecessor order. The emitted
searches added a stack reload in the visited loop. The relative form also
reconstructs the ring index from the query position and the offset.

The extension trials compare the original 32-byte spans with vector or
scalar operations. The staged forms load the upper half only when the lower
half matches. Each extension build passed 1,530 width checks at each of the
initial and lazy search sites, in addition to the existing search witnesses.

The selected writer build uses the direct append at four sites identified
by profiling the previous writer. Each native
site passed 600 append checks, including 120 admitted writes. All measured
builds preserved the 81 fixture streams and the 12 Silesia streams after
independent inflation and destination-prefix checks.

## Four-file screens

Each traversal used all six actor orders on dickens, reymont, webster, and xml.

| Variant | Mech | Paired Mech | libdeflate | Mech / paired Mech |
| --- | ---: | ---: | ---: | ---: |
| Unbiased candidate position | 0.731537 s | 0.724611 s | 0.720142 s | 1.0096× |
| Query-relative offset | 0.729296 s | 0.709051 s | 0.699691 s | 1.0286× |
| Vector comparison | 0.674815 s | 0.673215 s | 0.667216 s | 1.0024× |
| Vector comparison for long matches | 0.678720 s | 0.674622 s | 0.667118 s | 1.0061× |
| Vector comparison in two halves | 0.675430 s | 0.673347 s | 0.667201 s | 1.0031× |
| Scalar comparison in two halves | 0.689571 s | 0.681546 s | 0.674852 s | 1.0118× |
| Direct append at the four sampled sites | 0.672747 s | 0.673162 s | 0.666687 s | 0.9994× |

## Full M1 comparison for the selective writer

The selected writer saved 6.06 ms against paired Mech.
Each Mech worker won 81/81 fixtures forward and 80/81 in reverse.
The qualified result remains 2.070723 s.

| Traversal | Mech | Paired Mech | libdeflate | Mech / libdeflate |
| --- | ---: | ---: | ---: | ---: |
| Forward | 2.066507 s | 2.072475 s | 1.876377 s | 1.1013× |
| Reverse | 2.067173 s | 2.073324 s | 1.876591 s | 1.1016× |
| Pooled | 2.066840 s | 2.072900 s | 1.876484 s | 1.1014× |

The only fixture loss was prefix-natural-8192 in reverse, at 1.00884×
libdeflate for the candidate and 1.00464× for paired Mech.
Both binaries used the same linked code for this input. The selector calls
the appended parser at 33,025 bytes and above. The 8 KiB profile recorded
no samples in either full parser. A shared numeric region accounted for
357 of 604 sampled addresses.

[Short-input profile](short-input-profile.json.gz) · [Raw short-input samples](short-input-samples.tar.gz)

The fixture comparison preserved the 74 byte-identical streams and seven
smaller streams. All 12 Silesia files matched libdeflate at 67,509,984 bytes.
XML was faster than libdeflate in both directions.

The absolute file times average the traversal medians. Paired ratios use
the actor-order blocks.

| File | Mech | Paired Mech | libdeflate | Paired time ratio |
| --- | ---: | ---: | ---: | ---: |
| xml | 28.395 ms | 28.466 ms | 29.248 ms | 0.9693× |
| reymont | 81.533 ms | 81.853 ms | 81.104 ms | 1.0045× |
| webster | 420.726 ms | 421.412 ms | 416.964 ms | 1.0069× |
| dickens | 142.187 ms | 142.532 ms | 141.064 ms | 1.0103× |
| nci | 153.480 ms | 153.037 ms | 148.937 ms | 1.0293× |
| samba | 169.426 ms | 169.680 ms | 162.486 ms | 1.0477× |
| osdb | 85.752 ms | 86.008 ms | 78.080 ms | 1.0985× |
| sao | 114.735 ms | 115.030 ms | 102.725 ms | 1.1169× |
| ooffice | 83.779 ms | 83.980 ms | 72.183 ms | 1.1604× |
| mozilla | 539.314 ms | 542.113 ms | 465.342 ms | 1.1608× |
| mr | 122.125 ms | 122.410 ms | 99.850 ms | 1.2233× |
| x-ray | 125.388 ms | 126.379 ms | 78.502 ms | 1.5995× |

[All scores and medians](summary.json) · [Raw timing blocks and stream checks](observations.json.gz)

The selected writer replay reproduced the Mech object and executable byte
for byte and verified the pinned linked text and dispatch.

[Replay script](replay.py) · [Native inputs and layout settings](native-inputs.tar.gz) ·
[Replay hashes](replay-hashes.json) · [Qualified result](../match-result-branches/README.md)
