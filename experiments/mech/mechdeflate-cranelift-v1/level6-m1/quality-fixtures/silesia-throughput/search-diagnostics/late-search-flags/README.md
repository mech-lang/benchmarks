# Level 6 search flag reuse after register allocation

The emitted AArch64 code uses subtraction to set the flags of the
identical comparison that followed it. Where the value in a comparison
register is the constant one and the next instruction that defines it is
the flag materialization, the comparison uses the immediate form. A byte
extension after the OR of two Boolean registers is redundant. These
changes replace 30 machine words in the pinned Cranelift parser. The
compiled layout, all 899 symbol addresses, and the remaining 1,196,728
text bytes are identical to the two-probe worker.

The object and executable replayed byte for byte. The balanced four-file
screen saved 0.41 ms forward and 0.93 ms reverse against the same
two-probe worker with its original instructions.

## Full M1 comparison

| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 2.053900 s | 2.069966 s | 1.873601 s | 81/81 | 2/12 |
| Reverse | 2.057271 s | 2.071561 s | 1.874225 s | 81/81 | 2/12 |
| Pooled | 2.055586 s | 2.070763 s | 1.873913 s | 81/81 in both | 2/12 in both |

The new qualified absolute result is 15.14 ms below the previous
2.070723 s. It remains 0.986709 s above the 1.068877 s target. The
candidate kept 74 identical and seven smaller fixture streams. All 12
Silesia streams matched libdeflate at 67,509,984 bytes. All 93 streams
passed independent inflation and destination-prefix verification.

Xml and reymont won both traversals. Dickens was the closest pooled loss.
Webster was the closest loss in the forward traversal. The directional scores use
paired blocks. The absolute file times average traversal medians.

| File | Mech | Paired Mech | libdeflate | Mech / libdeflate forward | Mech / libdeflate reverse |
| --- | ---: | ---: | ---: | ---: | ---: |
| xml | 28.211 ms | 28.398 ms | 29.168 ms | 0.96559× | 0.96763× |
| reymont | 80.465 ms | 81.787 ms | 81.172 ms | 0.99586× | 0.98978× |
| dickens | 140.870 ms | 142.427 ms | 140.346 ms | 1.00193× | 1.00134× |
| webster | 416.939 ms | 420.657 ms | 415.958 ms | 1.00076× | 1.00886× |
| nci | 153.018 ms | 152.683 ms | 148.843 ms | 1.02065× | 1.02903× |
| samba | 168.389 ms | 169.727 ms | 162.472 ms | 1.03456× | 1.03684× |
| osdb | 85.265 ms | 85.819 ms | 78.148 ms | 1.08948× | 1.09138× |
| sao | 114.290 ms | 115.299 ms | 102.849 ms | 1.11447× | 1.10881× |
| mozilla | 537.369 ms | 541.138 ms | 464.811 ms | 1.15420× | 1.15715× |
| ooffice | 83.450 ms | 83.829 ms | 71.946 ms | 1.16108× | 1.16030× |
| mr | 121.834 ms | 122.314 ms | 99.851 ms | 1.22029× | 1.22270× |
| x-ray | 125.485 ms | 126.684 ms | 78.348 ms | 1.60090× | 1.60018× |

[Full scores and medians](summary.json) · [Every timing block and stream check](observations.json.gz) ·
[Replay](replay.py) · [Native inputs](native-inputs.tar.gz) ·
[Exact replay hashes](replay-hashes.json) · [Linked text comparison](replay-link-check.json) ·
[Pinned Cranelift parser and parent executable](../both-full-probes/README.md) ·
[Other candidates from this round](../search-refill-followups/README.md)
