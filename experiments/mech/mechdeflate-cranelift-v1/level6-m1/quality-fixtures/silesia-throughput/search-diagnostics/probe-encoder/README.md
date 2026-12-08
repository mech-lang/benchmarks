# Level 6 M1 encoder with prepared matches

Three producers prepare reusable outcomes for the existing encoder’s 35-visit initial search and 17-visit lookahead. The encoder still controls token selection, block splitting, and writing. It uses a record only when the input view and search limits match and the record covers the current minimum match length. Otherwise the original search runs. The timed calls include thread startup, independent history preparation, record allocation, and joining the producers.

The final diagnostic selects the frozen encoder for inputs through 1 MiB, using the existing cutoff for the large-input route. It selects the worker with both prepared searches for larger inputs. One executable makes this selection before the fixture warmup. Small inputs use the frozen encoder’s code and ordinary output allocator for the full call.

## Paired comparisons

Times are the average of the forward and reverse sums of per-file medians. A win in both orders requires each order’s paired time ratio to be at most one. The tests use all 81 fixture cases and all 12 Silesia files. Fixture timing uses three cycles of the six actor orders and Silesia uses one. The raw observations retain all elapsed times and losses.

| Prepared searches | Mech | Paired Mech | libdeflate | Fixture wins in both | Silesia wins in both |
| --- | ---: | ---: | ---: | ---: | ---: |
| Initial | 1.661703 s | 1.776620 s | 1.876725 s | 77/81 | 11/12 |
| Initial and lookahead | 1.589990 s | 1.815376 s | 1.920535 s | 80/81 | 11/12 |
| Initial and lookahead with size dispatch | 1.715408 s | 1.853808 s | 1.968475 s | 81/81 | 8/12 |

With size dispatch, the forward Silesia totals were 1.603909 s for the candidate, 1.824080 s for paired Mech, and 1.935943 s for libdeflate. The reverse totals were 1.826908 s, 1.883536 s, and 2.001007 s. The candidate lost on `nci`, `ooffice`, and `x-ray` in the forward order and on `mozilla` and `x-ray` in the reverse order. The forward `nci` control time in the initial-search run included a 605.38 ms observation among control observations otherwise near 136 ms.

All three builds reproduced all 93 frozen Mech streams and passed independent inflation and destination-prefix checks. Mech remained byte-identical to libdeflate on 74 fixtures and smaller on seven. All 12 Silesia streams matched libdeflate at 67,509,984 bytes in total.

## Per-file size-dispatch times

| File | Mech (ms) | Paired Mech (ms) | libdeflate (ms) | Mech / libdeflate paired ratio |
| --- | ---: | ---: | ---: | ---: |
| dickens | 99.445 | 129.630 | 146.973 | 0.64897× |
| mozilla | 474.726 | 474.699 | 484.492 | 0.97422× |
| mr | 94.086 | 110.984 | 104.695 | 0.89899× |
| nci | 130.922 | 142.219 | 155.426 | 0.93579× |
| ooffice | 75.273 | 75.513 | 76.238 | 0.98683× |
| osdb | 72.519 | 75.170 | 83.518 | 0.86436× |
| reymont | 54.449 | 75.189 | 85.526 | 0.62733× |
| samba | 137.124 | 153.923 | 172.353 | 0.79201× |
| sao | 88.065 | 94.630 | 105.248 | 0.83098× |
| webster | 339.281 | 386.107 | 440.211 | 0.76385× |
| x-ray | 126.429 | 109.472 | 83.419 | 1.45252× |
| xml | 23.091 | 26.272 | 30.376 | 0.76513× |

The experiment retains prepared records until the encoder returns. One `mozilla` invocation peaked at 462.5 MiB for the diagnostic and 69.8 MiB for the frozen worker, measured in separate processes. The qualified result remains 1.771395 s against the 1.068877 s target. [Qualified comparison](../retained-match-search/README.md)

## Reproduction

The replay uses the frozen parser object, worker, and native region from the [first-word match search replay](../retained-match-search/README.md). Supply the pinned fixture runtime archive and allocator object used in that build. The archive includes the adapter, the generated Cranelift kernels, and checks on the two changed branches and their continuations.

The replay reproduced the measured executable, native object, frozen small-input library, and producer host library byte for byte. The rebuilt worker reproduced all 93 streams.

```sh
python3 -B replay.py "$mech_probe_replay_output" \
  --base-artifact "$mech_frozen_parser_build" \
  --fixture-runtime "$mech_fixture_runtime" \
  --allocator "$mech_allocator"
```

[Raw observations and stream checks](observations.json.gz) · [Scores and source hashes](summary.json) · [Build inputs](inputs.tar.gz) · [Replayed hashes](replay-hashes.json) · [Replayed stream checks](replay-verified.json)
