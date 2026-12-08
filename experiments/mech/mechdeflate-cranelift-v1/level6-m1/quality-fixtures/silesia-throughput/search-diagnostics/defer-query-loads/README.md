# Level 6 M1 query loads

The previous profile attributed samples to the initial query and to the lookahead path. The new comparisons measure changes to when and how those words are loaded. [Previous profile and baseline](../scan-input-backing/README.md)

Long-only searches read the query at the wider comparison or checked fallback.
Lookahead loads a four-byte word after each existing four-byte guard. Those reads replace byte-by-byte assembly and its repeated checks.
The proven range of accepted match lengths covers the lookahead score.

## Full comparison

| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 1.860375 s | 1.890174 s | 1.873615 s | 81/81 | 8/12 |
| Reverse | 1.862490 s | 1.893052 s | 1.875244 s | 81/81 | 8/12 |
| Pooled | 1.861432 s | 1.891613 s | 1.874429 s | 81/81 in both | 8/12 in both |

Pooled Mech time was 0.99307× libdeflate. The matched comparison saved 30.18 ms and improved on the previous qualified time by 30.91 ms.
The remaining gap to 1.068877 s is 0.792555 s.

All 12 Silesia streams matched libdeflate byte for byte at 67,509,984 bytes.
The fixture streams remained 74 identical and 7 smaller.
All 93 outputs passed independent inflation and destination-prefix checks.
The refill bytes matched the previous qualified worker.

The per-file times average the two traversal medians. Ratios use the paired actor-order blocks.

| File | Mech | Paired Mech | libdeflate | Forward ratio | Reverse ratio | Pooled ratio |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| xml | 26.202 ms | 26.545 ms | 29.184 ms | 0.89744× | 0.89816× | 0.89780× |
| webster | 384.168 ms | 390.429 ms | 416.584 ms | 0.92272× | 0.92137× | 0.92204× |
| reymont | 75.018 ms | 76.280 ms | 81.205 ms | 0.92017× | 0.92617× | 0.92316× |
| dickens | 130.336 ms | 132.628 ms | 140.677 ms | 0.92761× | 0.92435× | 0.92597× |
| nci | 139.537 ms | 141.370 ms | 148.626 ms | 0.94178× | 0.93488× | 0.93832× |
| samba | 152.430 ms | 154.308 ms | 162.465 ms | 0.93961× | 0.93779× | 0.93870× |
| osdb | 74.317 ms | 75.479 ms | 78.226 ms | 0.95558× | 0.95127× | 0.95342× |
| sao | 99.267 ms | 101.016 ms | 102.713 ms | 0.96777× | 0.97082× | 0.96929× |
| mozilla | 482.074 ms | 489.615 ms | 464.485 ms | 1.03570× | 1.03920× | 1.03745× |
| ooffice | 75.361 ms | 76.635 ms | 72.092 ms | 1.04392× | 1.04644× | 1.04518× |
| mr | 112.006 ms | 113.888 ms | 99.694 ms | 1.12475× | 1.12355× | 1.12415× |
| x-ray | 110.717 ms | 113.418 ms | 78.478 ms | 1.41170× | 1.40909× | 1.41040× |

## All full comparisons

| Trial | Mech | mozilla forward | mozilla reverse | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | --- | --- |
| Combine checked word loads with the proved score range | 1.861432 s | 1.03570× | 1.03920× | 81/81 and 81/81 | 8/12 and 8/12 |
| Read the initial query later on long-only paths | 1.890172 s | 1.05151× | 1.05193× | 81/81 and 81/81 | 8/12 and 8/12 |
| Load checked lookahead words directly | 1.865199 s | 1.03867× | 1.04040× | 81/81 and 81/81 | 8/12 and 8/12 |
| Combine direct lookahead words and deferred initial queries | 1.862356 s | 1.03771× | 1.03794× | 80/81 and 80/81 | 8/12 and 8/12 |

## Fixture losses in the full comparisons

| Trial | Fixture | Forward | Reverse | Mech bytes | libdeflate bytes |
| --- | --- | ---: | ---: | ---: | ---: |
| Combine direct lookahead words and deferred initial queries | prefix-natural-8192 | 0.87110× | 1.01991× | 2,373 | 2,373 |
| Combine direct lookahead words and deferred initial queries | prefix-natural-65536 | 1.00652× | 0.95789× | 18,751 | 18,751 |

The dispatcher uses the short numeric phase below 33,025 bytes. The linked-text check verified that phase's instructions and symbol addresses for the candidates in this round.

## Seven-file screens

The screens covered mozilla, ooffice, mr, x-ray, osdb, sao, and webster.
Deltas sum the per-file median differences versus paired Mech.

| Trial | Forward delta | Reverse delta | mozilla forward | mozilla reverse | sao forward | sao reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Combine checked word loads with the proved score range | -21.776 ms | -22.473 ms | 1.03717× | 1.03728× | 0.96749× | 0.96649× |
| Combine direct lookahead words and deferred initial queries | -22.263 ms | -23.755 ms | 1.03800× | 1.03716× | 0.96628× | 0.96415× |
| Load checked lookahead words directly | -19.206 ms | -20.086 ms | 1.03917× | 1.03977× | 0.97276× | 0.97104× |
| Read the initial query later on long-only paths | -2.510 ms | -2.941 ms | 1.05420× | 1.05223× | 0.98610× | 0.97693× |
| Reuse the prepared scan extent for lookahead reads | -20.573 ms | -18.607 ms | 1.03961× | 1.04180× | 0.96678× | 0.96282× |
| Check the short predecessor with the subtraction flags | +0.784 ms | -0.428 ms | 1.05102× | 1.05177× | 0.98516× | 0.98433× |
| Read the initial query later in the wide search | +0.584 ms | -0.561 ms | 1.05663× | 1.05448× | 0.98393× | 0.97895× |

The packaged replay reproduced the object and worker byte for byte and checked all 899 symbol addresses.

[Full scores and build identities](summary.json) · [Every timing block and stream check](observations.json.gz)

[Replay command](replay.py) · [Replay inputs](native-inputs.tar.gz) · [Replayed hashes](replay-hashes.json) · [Linked text comparison](replay-link-check.json)

[Previous qualified run](../scan-input-backing/README.md)

Run the replay with the frozen parent worker and the pinned link inputs.

```sh
python3 -B replay.py "$mech_replay_output" bounded-score --base "$mech_frozen_parent" --host "$mech_fixture_host" --runtime "$mech_fixture_runtime" --allocator "$mech_allocator"
```
