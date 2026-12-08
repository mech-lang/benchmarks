# Consecutive literal groups in Level 6 on M1

The prepared-scan trial advances through four consecutive positions whenever their kept predecessor gaps prove that those bytes are literals. The repeated variant also consumes the literal prefix of a partial group. The scan tallies the same bytes in input order. Groups stop at the phase limit and stay inside one history ring segment.

On 4,916,665 bytes of prepared Silesia ranges, the quartet-only variant changed the median paired time by +1.55%. The repeated variant changed it by -2.62% overall and by -9.87% on x-ray. Both matched the reference tokens and frequency updates in all sampled ranges and 60 synthetic cases.

The full encoder tries the grouped Cranelift loop after an admitted literal update. Its short-history check conservatively skips only gaps of at least 16,384. The second full build reuses the next-position admission check, so a live long gap takes the existing search path. Both replayed executables matched the measured binaries byte for byte, with all 899 symbol addresses preserved.

## Full paired timings

Each direction used all six actor orders on all 12 Silesia files, with three cycles on each of the 81 fixtures. The Silesia totals sum the per-file medians. The pooled total averages both directions. All 93 streams passed independent inflation and destination-prefix checks. The fixture streams include 74 identical and seven smaller outputs. Silesia matched all 12 libdeflate streams byte for byte at 67,509,984 bytes.

| Build | Forward | Reverse | Pooled | Paired Mech | libdeflate | Change vs. paired Mech | Fixture wins forward / reverse | Silesia wins forward / reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| grouped-worker | 1.822413 s | 1.849413 s | 1.835913 s | 1.786821 s | 1.889624 s | +49.09 ms | 81/81 | 8/8 |
| reused-admission | 1.877314 s | 1.877999 s | 1.877656 s | 1.819808 s | 1.952106 s | +57.85 ms | 81/81 | 9/8 |

The best qualified Silesia time is **1.771395 s**. The target is 1.068877 s.

### grouped-worker

| File | Candidate (ms) | Paired Mech (ms) | libdeflate (ms) | Candidate / libdeflate forward | Reverse |
| --- | ---: | ---: | ---: | ---: | ---: |
| dickens | 127.124 | 126.923 | 143.219 | 0.88940× | 0.88560× |
| mozilla | 485.476 | 465.710 | 473.163 | 1.02855× | 1.02348× |
| mr | 110.082 | 109.500 | 102.986 | 1.07112× | 1.07628× |
| nci | 136.443 | 136.075 | 149.068 | 0.91509× | 0.91373× |
| ooffice | 73.496 | 71.464 | 72.118 | 1.01850× | 1.01948× |
| osdb | 77.724 | 70.907 | 78.217 | 0.99514× | 0.99283× |
| reymont | 71.649 | 71.406 | 81.422 | 0.87914× | 0.87867× |
| samba | 150.638 | 145.760 | 162.537 | 0.92623× | 0.92688× |
| sao | 102.596 | 92.730 | 102.700 | 0.99887× | 0.99890× |
| webster | 369.162 | 368.051 | 416.352 | 0.88684× | 0.88640× |
| x-ray | 106.047 | 102.931 | 78.587 | 1.34950× | 1.34054× |
| xml | 25.477 | 25.363 | 29.255 | 0.86801× | 0.87522× |

### reused-admission

| File | Candidate (ms) | Paired Mech (ms) | libdeflate (ms) | Candidate / libdeflate forward | Reverse |
| --- | ---: | ---: | ---: | ---: | ---: |
| dickens | 138.282 | 135.152 | 160.510 | 0.94207× | 0.81637× |
| mozilla | 493.840 | 465.934 | 492.838 | 0.87908× | 1.14311× |
| mr | 109.268 | 109.083 | 103.048 | 1.05588× | 1.06793× |
| nci | 139.019 | 138.318 | 151.722 | 0.91676× | 0.91008× |
| ooffice | 74.950 | 72.581 | 73.674 | 1.01527× | 1.02054× |
| osdb | 77.326 | 71.666 | 78.710 | 0.98508× | 0.97998× |
| reymont | 72.415 | 72.365 | 81.941 | 0.88263× | 0.88423× |
| samba | 156.477 | 151.641 | 169.200 | 0.90158× | 0.92577× |
| sao | 105.380 | 95.761 | 106.844 | 0.98513× | 0.98009× |
| webster | 379.857 | 378.918 | 425.857 | 0.89204× | 0.88366× |
| x-ray | 105.393 | 103.001 | 78.527 | 1.34354× | 1.34125× |
| xml | 25.449 | 25.387 | 29.234 | 0.87513× | 0.87223× |

The per-file rows average direction medians. The forward and reverse ratios use paired measurements within their direction.

[Raw observations and correctness checks](observations.json.gz) · [Scores and identities](summary.json) · [Replay command](replay.py) · [Replay inputs](native-inputs.tar.gz) · [Replay hashes](replay-hashes.json) · [Starting qualification](../retained-match-search/README.md)

Rebuild with the pinned Cranelift emitter and existing link inputs. The SHA-256 values are in the summary.

```sh
python3 -B replay.py "$replay_output" --emitter "$pinned_emitter" --host "$fixture_host" --runtime "$fixture_runtime" --allocator "$fixture_allocator"
```
