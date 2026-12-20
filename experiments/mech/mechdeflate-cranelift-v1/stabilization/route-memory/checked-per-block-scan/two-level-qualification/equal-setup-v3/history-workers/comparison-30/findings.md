# Short calls got faster, but the M1 score fell by one

The tuned experiment passed **357 of 372**, down from [358 on build 28](../comparison-28/findings.md). Default stayed at **116 of 372**. Both builds miss the joint goal. Keep the [runtime experiment](https://github.com/mech-lang/mech/commit/2c169727c853869fb23f54bd3c4e2aea9ec81b0e) separate from the review branches. It improves a measured cost in short calls, but the full run shows no overall advantage against libdeflate.

| Level | Setup | Tuned fixtures 28 → 30 | Default fixtures 28 → 30 | Tuned files 28 → 30 | Default files 28 → 30 |
|---|---|---:|---:|---:|---:|
| 6 | Reuse | 72 → 71 / 81 | 49 → 49 / 81 | 12 → 12 / 12 | 0 → 0 / 12 |
| 6 | Fresh | 81 → 80 / 81 | 58 → 58 / 81 | 12 → 12 / 12 | 0 → 0 / 12 |
| 12 | Reuse | 76 → 77 / 81 | 3 → 3 / 81 | 12 → 12 / 12 | 0 → 0 / 12 |
| 12 | Fresh | 81 → 81 / 81 | 6 → 6 / 81 | 12 → 12 / 12 | 0 → 0 / 12 |

In the [equal setup protocol](../../PLAN.md) both peers either create the compressor once outside timing or create and destroy it on every timed call. Both pay for their output and its release. All four groups count. The primary score uses separate medians, with an additional check using differences within the same round. The latter gives tuned 356/372, including 76/81 at Level 12 with reuse. Neither the paired check nor a repeat replaces any primary outcome.

## Where the score changed

- Level 6 natural 8 KiB lost under both policies. With reuse Mech improved from 55.077 to 53.625 µs and libdeflate from 58.299 to 51.007 µs. Fresh, Mech improved from 59.160 to 56.007 µs and libdeflate from 63.820 to 55.840 µs. The unchanged peer improved more. In the [two-order repeat](../repeats-30/README.md) reuse lost both times and fresh won both times.
- The only tuned gain was Level 12 natural 1 KiB with reuse, at 52.582 µs against 52.607 µs. Mech won four of twelve rounds and the paired median had Mech 25.55 ns slower. The other 1 KiB text record lost. Both Level 6 text records at 1 KiB lost every round with reuse in both repeats.
- Default Level 12 fresh gained the high-entropy 32-byte case and lost random 64 bytes. Overall, Mech slowed on 9/324 tuned fixture comparisons and 7/48 Silesia comparisons. C slowed on 11 and 8 respectively. Default Mech slowed on 23 and 13, C on 36 and 29. Both peers moved substantially on long inputs. The work change alone cannot explain those shifts.

[Every Silesia timing change](silesia-deltas.md) covers both configurations, policies, levels and peers. [Absolute file times](README.md) include CPU and threads. The [tuned changes](tuned-changes.csv) and [default changes](default-changes.csv) include controls and all fixtures. See [all tuned losses](changes.md), [counts](counts.csv), [paired rounds](paired.csv) and [disagreements](disagreements.csv).

## What changed in the runtime

The [patch](../proof-30/runtime.patch) against [the integration build](https://github.com/mech-lang/mech/commit/cec8de0b834b7a33e60e8fecde2e81ab56857f7b) changes the runtime by +18/−3 lines and tests by +14/−0. Compiler, Mech source, configuration and ABI changes are zero. A closed scalar trace can pay its complete proved work bound by checked subtraction from the call's allowance. The trace cannot pass a ledger to a worker or heap, extend the charge or carry a balance into the next call. It therefore needs no new global ledger identity. Nested roots and an exhausted identity space are still rejected. Mutable or shared work accounts retain their identities. No path selection depends on a workload name or value.

In the linked entry the [old](../proof-30/entry-28.s) global compare-and-swap disappeared and the [new](../proof-30/entry-30.s) stack frame fell from 352 to 256 bytes. The [421 native tests](../proof-30/native.log) passed. Both [tuned](../proof-30/checks30/) and [default](../proof-30/checksdefault30/) passed ABI, capacity, retained result, concurrent call and lifetime checks. Per level those include 8,245 capacity comparisons, 24,735 preserved denials and 1,024 overlapping calls on eight threads. Every timed role checked prefix, stream and inflation before and after collection.

## Short calls

Across the nine reused short fixtures, the [short-only comparison](../proof-30/short/cases.csv) showed the following medians in ns. Ratios use the median of the individual ratios.

| Settings | Order | Mech 28 → 30 | C 28 → 30 | Mech/C 28 → 30 |
|---|---|---:|---:|---:|
| Tuned | Forward | 23.193 → 22.339 | 15.584 → 15.137 | 1.511 → 1.476 |
| Tuned | Reverse | 22.868 → 22.543 | 15.097 → 15.137 | 1.519 → 1.489 |
| Default | Forward | 142.049 → 143.229 | 15.137 → 15.137 | 9.384 → 9.448 |
| Default | Reverse | 141.113 → 141.887 | 15.137 → 15.137 | 9.339 → 9.424 |

All 18 tuned reuse observations improved on Mech time. Six of the nine tuned fresh observations slowed in reverse order. The [128 changes](../proof-30/short/changes.csv), [6,144 batches](../proof-30/short/batches.csv), [totals](../proof-30/short/totals.csv) and [raw logs](../proof-30/short-raw/) retain both directions. The all-fixture repeat confirmed the tuned short improvement, while the default effect changed direction.

In the full run the reused tuned empty call took 21.08 ns at Level 6 and 21.16 ns at Level 12 against 12.94 ns for C at both levels. All nine tuned short cases cleared 50 ns but still lost. Alternating empty and eight-byte calls cost 1.000× the fixed-time mean at Level 6 tuned and 2.725× at default. The controls stay outside the 372 comparisons.

## Other interface experiments

These separate M1 fixture trials tested ownership and layout. Each passed 81/81 fresh at each level. Scores below are reused wins out of 81. The last column counts reused short observations above 19 ns out of 272 across both orders. The original interface was restored for build 30. None of these fixture scores includes a Silesia result.

| Trial | Change | L6 / L12 medians | L6 / L12 passing both checks | Slow short observations |
|---|---|---:|---:|---:|
| [29](../../call-profiles/fixture-check/results29/README.md) | Standard Arc, private output | 77 / 79 | 77 / 79 | 0 |
| [29b](../../call-profiles/fixture-check/results29b/README.md) | Two owners share a release flag | 79 / 78 | 78 / 78 | 4 |
| [29c](../../call-profiles/fixture-check/results29c/README.md) | Whole-word private write | 78 / 80 | 77 / 80 | 40 |
| [29d](../../call-profiles/fixture-check/results29d/README.md) | Separate cache line for the flag | 77 / 80 | 77 / 80 | 40 |
| [29e](../../call-profiles/fixture-check/results29e/README.md) | Acquire storage before projection | 77 / 78 | 76 / 78 | 80 |

With Arc, Mech took 14.16–16.20 ns but won only 119/272 by both checks. Other layouts moved the slow observations to different lengths and capacities. Moving the flag to a separate cache line left the same 40 slow comparisons. A benchmark covering only the named inputs would have missed several regressions.

## Timing and replay

Apple M1, macOS 27.2.1, rustc 1.96.0-nightly ec818fda3, Apple clang 17.0.0. Each value below sums 129,576 timed calls in seconds, including the controls. Process CPU includes workers. Tuned Mech used up to four threads at Level 6 and one at Level 12. Default and C used one.

| Settings | Setup | Mech elapsed / CPU | C elapsed / CPU | Max threads Mech / C |
|---|---|---:|---:|---:|
| Tuned | Reuse | 121.739 / 135.323 | 149.187 / 149.181 | 4 / 1 |
| Tuned | Fresh | 121.638 / 135.230 | 149.680 / 149.676 | 4 / 1 |
| Default | Reuse | 249.788 / 249.774 | 149.357 / 149.354 | 1 / 1 |
| Default | Fresh | 249.785 / 249.779 | 149.842 / 149.840 | 1 / 1 |

The [plan and build pins](https://github.com/mech-lang/benchmarks/commit/8df333696df6e4f68e31c8c2af39a823b0f8596d) preceded timing. The [short results](https://github.com/mech-lang/benchmarks/commit/118ea1f3c1c057adae8f9b729989afcc4cfd1401) preceded both full runs. The [full results and repeat plan](https://github.com/mech-lang/benchmarks/commit/60236f73f5a7bd256bb5b2f4f508dcf4d4cfb91c) preceded the order check. Replays of the [tuned](../../results/m1-native30/raw.txt) and [default](../../results/m1-nativedefault30/raw.txt) logs reproduced all 752 rows including eight controls and the [totals](totals.csv). M3 and independent unseen-file review remain outstanding.
