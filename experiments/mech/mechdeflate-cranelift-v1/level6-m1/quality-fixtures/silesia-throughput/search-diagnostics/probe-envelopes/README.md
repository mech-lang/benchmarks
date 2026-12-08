# Level 6 M1 reuse of prepared match probes

A producer follows an independent parse start and stores reusable match outcomes. Its two-budget record stores the best match within the original 17 and 35 predecessor visits. If a qualifying long match is already selected, lowering the floor preserves its position and width. A higher floor can discard that match without visiting the chain again. The cache check includes the short-distance rule and the nice-length cutoff. The selected-budget variant records the budget actually used. It records the floor of a miss so a lower-floor query can take the ordinary search.

The consumer starts up to 257 bytes later in the window and its initial floor varies around the producer’s estimate. The validated ranges covered 4,890,892 bytes across all 12 Silesia files. An independent parse start supplied 1,563,563 of 1,621,011 queries (96.46%) and covered 96.62% of candidate visits. A second start supplied 98.77% of queries. With records already available, the paired consumer changed by -71.13% with one start and -71.70% with two. This timing covers record reads and ordinary fallbacks.

All actors returned the same frontier, pending match, tokens and Huffman frequency counts. The witness checked 170,112 combinations of floors and budgets on synthetic inputs. Additional cases checked changes at visits 18 and 35, the first nice match, and a three-byte match at distance 8,193.

## Record generation and consumption

The Rust host schedules the same Cranelift kernels across independent prepared windows. It charges table clearing, record generation, scheduling, and the consumer. The third row also charges three 16 KiB fills for each independent worker, including the preceding 32 KiB and its epoch rebasing. The direct control in this row refills one 16 KiB window from retained history. The direct controls for the other rows reuse prepared history.

The order is balanced across actor slots and traversals. Each item contains 25 ranges. Producers can lead the consumer by at most eight ranges. The caller reserves the test buffers before timing. One, two, and three producer threads run alongside one consuming thread. Times are median paired changes against each run's own direct control.

| Record and history policy | Serial | One producer | Two producers | Three producers |
| --- | ---: | ---: | ---: | ---: |
| Both budgets | +67.69% | +45.15% | -20.08% | -40.88% |
| Requested budget | +41.43% | +11.54% | -36.70% | -49.20% |
| Requested budget and private history | +51.62% | +32.41% | -27.85% | -47.91% |

The next table includes history preparation. Absolute times are medians for each file's batch of 25 sampled ranges.

| File | Direct (ms) | Three producers (ms) | Paired change |
| --- | ---: | ---: | ---: |
| dickens | 4.805 | 2.203 | -54.19% |
| mozilla | 2.965 | 1.588 | -46.47% |
| mr | 4.397 | 2.212 | -49.67% |
| nci | 1.918 | 1.006 | -47.53% |
| ooffice | 3.448 | 1.808 | -47.55% |
| osdb | 2.663 | 1.473 | -44.91% |
| reymont | 4.338 | 2.035 | -53.08% |
| samba | 2.657 | 1.479 | -44.69% |
| sao | 4.537 | 2.311 | -48.99% |
| webster | 3.632 | 1.766 | -51.71% |
| x-ray | 3.727 | 2.087 | -43.90% |
| xml | 1.734 | 1.022 | -41.74% |

These trials cover match parsing and, in the last comparison, history preparation. End-to-end qualification still uses the **1.771395 s** frozen encoder and its complete 81-fixture and Silesia results. Its target is 1.068877 s.

[Raw observations and correctness checks](observations.json.gz) · [Summary and hashes](summary.json) · [Replay inputs](inputs.tar.gz) · [Replay script](replay.py) · [Replay verification](replay-hashes.json) · [Starting qualification](../retained-match-search/README.md)


Replay the seven Cranelift kernels and both Rust timing hosts with the pinned emitter and toolchain.

```sh
python3 -B replay.py "$probe_replay_output" --emitter "$pinned_cranelift_emitter"
```
