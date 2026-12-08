# Level 6 packed history gap stores

The AArch64 refill groups two adjacent 16-bit gaps with a bitfield insert and
writes them as one 32-bit value. Each four-position refill uses four history
stores across the two rows instead of eight. Head updates retain their order.
The existing parser guards establish disjoint ranges for input, heads, and history.
The native witness checked 528,236 positions in 66 cases against the ordered model.
The linked check confined the build change to the existing refill kernel slot.
The replay produced the same object and worker byte for byte.

## Full M1 comparison

| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 2.028811 s | 2.041141 s | 1.873195 s | 81/81 | 4/12 |
| Reverse | 2.031598 s | 2.043521 s | 1.873983 s | 81/81 | 4/12 |
| Pooled | 2.030204 s | 2.042331 s | 1.873589 s | 81/81 in both | 4/12 in both |

Mech finished at 1.08359× libdeflate's pooled time. The matched comparison saved
12.13 ms. The measured time fell 14.31 ms below the previous qualified
result and remained 0.961327 s above the 1.068877 s target.

Dickens, reymont, webster, and xml won in both traversals. All Silesia streams
matched libdeflate byte for byte at 67,509,984 bytes. The 74 identical fixture
streams and seven smaller streams passed independent inflation and destination
prefix checks.

Per-file times average the traversal medians. Ratios use the paired actor-order blocks.

| File | Mech | Paired Mech | libdeflate | Forward ratio | Reverse ratio |
| --- | ---: | ---: | ---: | ---: | ---: |
| xml | 27.751 ms | 28.128 ms | 29.191 ms | 0.95002× | 0.94978× |
| reymont | 79.626 ms | 80.251 ms | 81.221 ms | 0.97806× | 0.98175× |
| webster | 410.197 ms | 414.131 ms | 416.244 ms | 0.98502× | 0.98513× |
| dickens | 138.776 ms | 139.806 ms | 140.470 ms | 0.98901× | 0.98747× |
| samba | 166.218 ms | 167.327 ms | 162.580 ms | 1.02190× | 1.02254× |
| nci | 153.027 ms | 152.718 ms | 148.782 ms | 1.02723× | 1.02931× |
| osdb | 83.984 ms | 84.657 ms | 78.140 ms | 1.07343× | 1.07616× |
| sao | 112.865 ms | 113.366 ms | 102.571 ms | 1.09926× | 1.10064× |
| mozilla | 529.800 ms | 532.956 ms | 464.210 ms | 1.13914× | 1.14009× |
| ooffice | 82.356 ms | 82.846 ms | 72.047 ms | 1.14364× | 1.14205× |
| mr | 121.430 ms | 121.455 ms | 99.624 ms | 1.21676× | 1.21895× |
| x-ray | 124.174 ms | 124.689 ms | 78.509 ms | 1.59390× | 1.58049× |

## Refill trials

The screen used dickens, nci, reymont, samba, webster, and xml. Every variant
reproduced the 93 streams. Negative differences indicate less time than paired
Mech across the six files.

| Refill | Forward delta | Reverse delta |
| --- | ---: | ---: |
| Four gaps in each store | -1.911 ms | -1.463 ms |
| Two gaps in each store | -6.271 ms | -6.410 ms |
| Two gaps with earlier hash calculations | -5.451 ms | -7.466 ms |
| Two gaps with early head reads | +1.126 ms | +1.360 ms |

The earlier hash schedule took 2.031129 s in its full comparison.
It saved 13.37 ms in that paired run.
It won 81/81 fixtures and 4/12 Silesia files in both traversals. The standard two-gap
schedule had the lowest measured corpus time and became the qualified worker.

A disk-space error interrupted the earlier schedule's reverse traversal. The recovery
kept its ten saved rows and measured mozilla and dickens at their original reverse-order
indices. The interruption log includes the unsaved mozilla medians.

[Both full comparisons and build identities](summary.json) ·
[Every timing block and stream check](observations.json.gz) ·
[Interruption log](early-timing-interruption.log) · [Recovery record](early-timing-resume.json)

[Replay command](replay.py) · [Replay inputs](native-inputs.tar.gz) ·
[Replayed hashes](replay-hashes.json) · [Linked text check](replay-link-check.json) ·
[Previous qualified build](../return-copy/README.md)
