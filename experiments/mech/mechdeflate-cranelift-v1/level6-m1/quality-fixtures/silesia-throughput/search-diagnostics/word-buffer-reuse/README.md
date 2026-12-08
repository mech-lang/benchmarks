# Level 6 in-place output appends

The existing writer checks that the current backing is writable and that it
has enough capacity. The direct variant writes the word and advances the
bit accumulator immediately when those checks permit reuse. The original
copy-on-write path handles allocation and other ownership transitions.

An ownership-only variant checks for a changed owner before retaining or
releasing it. A capacity variant also uses the capacity branch to avoid
checking the requested capacity against itself on the reuse path.

At the eight append sites, the native ownership witness checked 1,296
transitions, including identical, distinct, and missing owners. The direct
and capacity variants each checked 4,800 calls. Of these, 960 permitted an
in-place write with exact bytes and an unchanged owner count. Every candidate
also preserved the 93 linked streams and destination prefixes.

## Four-file screen

Dickens, reymont, webster, and xml ran in all six actor orders in both traversals.

| Change | Mech | Paired Mech | libdeflate | Mech / paired Mech |
| --- | ---: | ---: | ---: | ---: |
| Branch on ownership change | 0.680642 s | 0.677866 s | 0.671746 s | 1.0041× |
| Write directly on reuse | 0.673472 s | 0.675230 s | 0.668097 s | 0.9974× |
| Carry the checked capacity into the append | 0.672681 s | 0.673533 s | 0.668047 s | 0.9987× |

## Full direct-append comparison

The direct variant saved 14.03 ms against paired Mech.
Both Mech and libdeflate took markedly longer in the forward traversal.
The qualified absolute result remains 2.070723 s.
The raw observations retain both traversals and every actor order.

| Traversal | Mech | Paired Mech | libdeflate | Mech / libdeflate |
| --- | ---: | ---: | ---: | ---: |
| Forward | 2.135301 s | 2.160396 s | 1.974646 s | 1.0814× |
| Reverse | 2.071289 s | 2.074246 s | 1.878573 s | 1.1026× |
| Pooled | 2.103295 s | 2.117321 s | 1.926610 s | 1.0917× |

The direct variant won 81/81 fixtures in each traversal and preserved 74
identical streams and seven smaller ones. All 12 Silesia streams independently
inflated and matched libdeflate byte for byte at 67,509,984 bytes.
The timing counts were 4/12 forward and 2/12 reverse. XML was the common win.

Per-file times average the two traversal medians. The directional scores use
paired timings within each actor-order block.

| File | Mech | Paired Mech | libdeflate | Forward ratio | Reverse ratio |
| --- | ---: | ---: | ---: | ---: | ---: |
| osdb | 86.545 ms | 88.380 ms | 81.308 ms | 0.7668× | 1.1075× |
| reymont | 83.133 ms | 84.807 ms | 84.510 ms | 0.8846× | 1.0076× |
| xml | 28.902 ms | 29.031 ms | 29.708 ms | 0.9732× | 0.9699× |
| sao | 119.762 ms | 119.627 ms | 108.126 ms | 1.1129× | 0.8608× |
| webster | 423.286 ms | 424.782 ms | 428.538 ms | 0.9810× | 1.0089× |
| dickens | 141.907 ms | 142.629 ms | 140.673 ms | 1.0068× | 1.0104× |
| samba | 176.749 ms | 177.564 ms | 169.832 ms | 1.0299× | 1.0321× |
| nci | 161.783 ms | 159.642 ms | 155.098 ms | 1.1395× | 1.0258× |
| ooffice | 86.434 ms | 86.428 ms | 73.988 ms | 1.1641× | 1.1608× |
| mozilla | 541.877 ms | 551.122 ms | 472.732 ms | 1.1943× | 1.1674× |
| mr | 126.719 ms | 126.884 ms | 103.336 ms | 1.2353× | 1.2243× |
| x-ray | 126.197 ms | 126.426 ms | 78.762 ms | 1.5741× | 1.6014× |

[Per-file and fixture scores](summary.json) · [All timing blocks](observations.json.gz)

The saved replay reproduced the compiled direct-append object and linked
worker byte for byte. It also verified the fixed original text and dispatch.

[Native inputs and layout settings](native-inputs.tar.gz) · [Rebuild script](replay.py) ·
[Replay hashes](replay-hashes.json) · [Qualified timing](../match-result-branches/README.md)
