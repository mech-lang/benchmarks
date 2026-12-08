# Level 6 candidate positions in complete windows

The position walk carries the absolute input offset of each candidate.
It subtracts the recorded predecessor gap to continue the search.
A fixed bias keeps subtraction in range even for expired records and
preserves the ring index. On a hit, the walk converts the selected
position to a distance. The checked boundary paths handle positions
outside the complete window.

The full build selects the position parser for inputs of at least
33,025 bytes, the first length admitting a full search at position
32,767. The original parser handles shorter inputs. The linked
build preserves 169 text symbol addresses. Its original text section
is byte-identical before relocation, with one checked call redirected
to the Cranelift selector.

## Three-file screen

The screen covered dickens, xml, and webster in all six actor orders
in both directions. The control was the previous combined-search
worker. Both candidates reproduced all 81 fixture streams and
all 12 Silesia streams after independent inflation and destination
prefix checks.

| Build | Mech | Paired Mech | libdeflate | Change vs paired Mech |
| --- | ---: | ---: | ---: | ---: |
| Position walk | 0.711597 s | 0.727018 s | 0.630870 s | -2.12% |
| Position walk with suffix cutoff | 0.750621 s | 0.716305 s | 0.623626 s | +4.79% |

The suffix cutoff skips candidates that are closer than the most recent
possible suffix match and charges each skipped visit to the original
budget. The native witness checked 38,880 indexed cases across ring
wraps. It covered 1,557 such rejected visits and 349 exhausted budgets.
The full build uses the faster position walk.

[Position witness](position-witness.json) · [Suffix cutoff witness](near-witness.json)

## Full M1 comparison

The position parser saved 267.58 ms
against the paired qualified worker (10.31%).
It also improved the prior qualified absolute time of
2.562055 s. The target is
1.068877 s.

| Traversal | Mech | Paired Mech | libdeflate | Mech / libdeflate |
| --- | ---: | ---: | ---: | ---: |
| Forward | 2.351218 s | 2.627631 s | 1.916210 s | 1.227× |
| Reverse | 2.303982 s | 2.562726 s | 1.876802 s | 1.228× |
| Pooled | 2.327600 s | 2.595179 s | 1.896506 s | 1.227× |

Mech won **81/81 fixtures forward and 81/81 in reverse**.
The fixture timing used three cycles of all six actor orders in each
direction. Its pooled geometric mean was 0.245×
libdeflate. All 74 matching streams and all seven smaller streams
were preserved. The 12 Silesia streams matched libdeflate byte
for byte, totaling **67,509,984 bytes**. Silesia timing wins were
0/12 in each direction.

Per-file times average the two traversal medians. Files are ordered
by the candidate's time relative to libdeflate.

| File | Previous Mech | Mech | libdeflate | Mech / libdeflate |
| --- | ---: | ---: | ---: | ---: |
| dickens | 172.076 ms | 156.734 ms | 140.939 ms | 1.112× |
| reymont | 105.042 ms | 91.753 ms | 81.287 ms | 1.129× |
| webster | 525.331 ms | 472.950 ms | 416.336 ms | 1.136× |
| xml | 39.150 ms | 33.252 ms | 29.269 ms | 1.136× |
| samba | 217.345 ms | 191.585 ms | 162.566 ms | 1.179× |
| sao | 132.278 ms | 123.642 ms | 102.866 ms | 1.202× |
| nci | 219.127 ms | 179.779 ms | 149.071 ms | 1.206× |
| osdb | 104.279 ms | 94.779 ms | 78.341 ms | 1.210× |
| ooffice | 97.563 ms | 91.294 ms | 72.158 ms | 1.265× |
| mozilla | 686.629 ms | 620.322 ms | 485.208 ms | 1.278× |
| mr | 154.333 ms | 135.869 ms | 99.850 ms | 1.361× |
| x-ray | 142.025 ms | 135.641 ms | 78.615 ms | 1.725× |

[All fixture and Silesia results](summary.json) · [Raw observations and stream checks](observations.json.gz)

## Rebuild

The replay regenerated the Cranelift parser and selector, linked the
measured executable, and checked the original text and all 169
linked addresses. The replay command uses the pinned compiler tool,
prior Mech object and worker, fixture host and runtime, and allocator.

[Native inputs](native-inputs.tar.gz) · [Build identities](build-pins.json) ·
[Replay command](replay.py) · [Replay hashes](replay-hashes.json) ·
[Prior qualification](../parser-block-placement/README.md)
