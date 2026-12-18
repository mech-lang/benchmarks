# Exact allocation and worker startup on the M1

**Release status remains on hold.** These development experiments on December 17, 2026 follow [the earlier checkpoint](../README.md). They preserve the earlier measurements and the December 13 rejection. No new full 558-comparison result is claimed.

Run `bash replay.sh` from this directory with Python 3.11 or newer. This checks the prior checkpoint, verifies the new archive digest, independently reconstructs three screens from their raw blocks and replays the direct and worker comparisons. It requires no compressor executable or private corpus. [All measurements](ledger/points.csv), [individual misses and order splits](ledger/nonwins-or-split.csv), [artifact identities](ledger/identities.txt) and [counting rules](../CLOCK.md) accompany the [raw data](followup.tar.gz).

## Level 12

The compiled solution uses the proven output count of a total, one-for-one unsigned word map. It passes that count through the normal checked allocator. Filtered and unproven iterators keep the existing growth logic. The initial power-of-two reservation raised work admission on 312 cases. Compiler `c3b4977b121085c2d46dfc03c2622502db26e4c6` uses the exact count. The compiler retry and the package passed the four external consumer checks, including resource boundaries. This was a development build using existing dependencies. The separate clean compiler build was killed by signal 9 during mech-math, with Cargo exit 101. Its result is a failure.

| Immutable visit plan | Below peer out of 48 | Individual leg misses out of 96 |
|---|---:|---:|
| Original | 31 | 35 |
| Rounded reservation | 37 | 22 |
| Exact reservation | 42 | 12 |

Each [short screen](ledger/subpanel.log) used 3,550,464 measured calls in 18,432 positive intervals. Five crossed scores on the 4,096-byte input and one on the 8,192-byte input remain above parity. The [by-input results](ledger/clock.log) include regressions. The screen reuses development inputs. It excludes most release fixtures, the full corpus and final unseen evaluation.

The matched experiment linked alternate module objects to the same runtime in baseline, candidate, candidate, baseline order. Compared with libdeflate on all 81 fixtures, the two candidate trials had 75 and 76 lower reused medians, and 81 and 81 lower fresh medians. Each fresh trial has one unresolved interval. Empty, one-byte, seven-byte, reymont-prefix-1024 and prefix-natural-1024 missed both reused trials. The 320-overlap fixture missed one. The separate stress panel includes x-ray and five fixtures. Its repetitions stay separate from the 81-fixture panel. For [enabled versus disabled](ledger/direct-ablation.csv) the median of the 81 reused ratios was 0.9971 and 0.9972. Shared-machine measurements of this size warrant caution. These are point estimates.

On the separate [354-case instrumented run](ledger/footprint.log), all inputs, compressed sizes and output hashes matched. Work fell on 312, backing allocations and copied bytes fell on 137, and peak live payload fell on 131. None of these counters increased. Four cases had more page faults. For the 200,003-byte consumer check, the Level 12 work threshold dropped from 1,560,493,937,669,909 to 1,560,493,926,659,819. Timing, page faults and work units measure different things.

## Level 6

[The experimental patch](worker-start.patch) applies to `8c3a379bf465110be472ac7acb6be04ffa5e8740`. It derives the earliest full wave from the history window, worker count, stripe size and read reserve. It was evaluated separately from exact allocation. The Level 12 module stayed byte-identical. The comparison uses two passes in each configuration, 12 files and ten prefix lengths, [with every input and output matched](ledger/wave-observations.csv).

At exactly 1 MiB all six broad-alphabet cases improved with reuse, by a ratio of sums of 0.568 and 0.566. All six other cases regressed, to 1.133 and 1.131. Both orders and fresh contexts agree on the direction. The worker scope starts before the source selects a parser. A lower byte threshold can start workers even when their output is unused. This intervention is rejected. The [breakdown](ledger/wave-summary.csv) uses the source's existing alphabet condition for analysis only. The compiler gained no classifier.

## Accounting

[Implementation line counts](ledger/lines.csv) and [actual packaged source sizes](ledger/packaged-lines.csv) cover the exact-count branch. Relative to the pinned compiler base, there were 30 nonblank compiler lines added and 3 removed, 10 runtime lines added, and 16 template lines added and 8 removed. The two Mech encoders remain at 2,509 and 3,103 nonblank lines. No shared-library or encoder lines changed in this candidate. The worker experiment has a separate 26 added and 7 removed physical lines including its test. It is excluded from the candidate totals. The offline review scripts and raw evidence are separate from all measured implementations.
