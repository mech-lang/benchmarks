# Level 6 match-return copies and literal counts

The M1 comparison targeted nci and samba, the closest Silesia losses in the previous run.
The selected Cranelift build reuses two pairs of private spill slots at four copy sites.
Its control-flow proof checks 65,189 states and verifies the physical registers at the exits.
The build also removes a duplicate literal-count lookup on the admitted route.
The out-of-bounds route still records the original error.
The replay reproduced the object and worker byte for byte. The combined rewrite changes 31
instruction words and preserves all 899 linked symbol addresses.

## Full M1 comparison

| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 2.045049 s | 2.052482 s | 1.874282 s | 81/81 | 4/12 |
| Reverse | 2.043978 s | 2.052436 s | 1.874259 s | 81/81 | 4/12 |
| Pooled | 2.044514 s | 2.052459 s | 1.874271 s | 81/81 in both | 4/12 in both |

The pooled Mech time is 1.09083× libdeflate and 8.02 ms below the previous
qualified time. The paired Mech comparison saved 7.95 ms. The remaining gap to
the 1.068877 s target is 0.975636 s.

Dickens, reymont, webster, and xml won both traversals. All 12 Silesia outputs match libdeflate
byte for byte at 67,509,984 bytes total. The fixtures retain 74 identical and seven smaller
streams. All 93 streams and their destination prefixes passed independent verification.

Per-file times average the forward and reverse medians. Ratios use the paired timing blocks.

| File | Mech | Paired Mech | libdeflate | Forward ratio | Reverse ratio |
| --- | ---: | ---: | ---: | ---: | ---: |
| xml | 28.171 ms | 28.287 ms | 29.211 ms | 0.96501× | 0.96390× |
| reymont | 80.214 ms | 80.391 ms | 81.081 ms | 0.99085× | 0.98771× |
| webster | 414.022 ms | 415.241 ms | 416.131 ms | 0.99563× | 0.99342× |
| dickens | 140.134 ms | 140.460 ms | 140.595 ms | 0.99495× | 0.99915× |
| nci | 152.992 ms | 153.183 ms | 148.718 ms | 1.02794× | 1.02856× |
| samba | 167.419 ms | 168.150 ms | 162.727 ms | 1.02775× | 1.02934× |
| osdb | 84.946 ms | 85.438 ms | 78.479 ms | 1.08813× | 1.08039× |
| sao | 113.434 ms | 114.250 ms | 102.720 ms | 1.10518× | 1.10335× |
| mozilla | 533.809 ms | 536.369 ms | 464.298 ms | 1.14914× | 1.14652× |
| ooffice | 82.896 ms | 83.326 ms | 72.082 ms | 1.14993× | 1.15141× |
| mr | 121.633 ms | 121.905 ms | 99.725 ms | 1.22060× | 1.21826× |
| x-ray | 124.845 ms | 125.460 ms | 78.505 ms | 1.59048× | 1.58941× |

## Six-file screens

Each screen covered dickens, nci, reymont, samba, webster, and xml. All variants passed
the complete 93-stream comparison. The table shows elapsed-time differences from the
paired qualified Mech worker.

| Change | Forward difference | Reverse difference |
| --- | ---: | ---: |
| Pair the return copies | -0.800 ms | -0.757 ms |
| Reuse the spill slots | -0.640 ms | -1.486 ms |
| Simplify match-selection checks | +0.862 ms | -0.547 ms |
| Remove the duplicate literal-count lookup | -1.943 ms | -2.520 ms |
| Reuse the spill slots and remove the duplicate lookup | -2.456 ms | -2.345 ms |

[Full scores and medians](summary.json) · [Every timing block and stream check](observations.json.gz)

[Replay command](replay.py) · [Replay inputs](native-inputs.tar.gz) ·
[Replayed hashes](replay-hashes.json) · [Linked text check](replay-link-check.json) ·
[Previous qualified build](../short-fixed-mask/README.md) ·
[Independent profiles](../short-fixed-mask/profiles/README.md)
