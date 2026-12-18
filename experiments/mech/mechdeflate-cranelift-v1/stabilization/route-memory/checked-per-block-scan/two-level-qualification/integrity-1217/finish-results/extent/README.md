# MechDeflate Level 6 on Apple M1, 18 December 2026

**Development result.** The updated compiler reduced time by 14.5–15.7% on the input behind both Level 6 qualification misses. On a separately generated test with the same scheduling problem, it reduced time by 11.5–12.0%. The previous [release decision](../qualification/verdict.json) remains rejected. No formal decision covers the new compiler yet.

| Case | Lifetime | First pass, old → new (µs) | Second pass, old → new (µs) | New Mech / libdeflate |
|---|---|---:|---:|---:|
| heldout-mixed-131073 | Reused | 760.3 → 646.1 | 765.3 → 645.4 | 0.671×, 0.670× |
| heldout-mixed-131073 | Fresh | 762.4 → 651.7 | 766.8 → 649.7 | 0.673×, 0.670× |
| span-3-21001 | Reused | 781.6 → 686.8 | 779.3 → 685.7 | 0.748×, 0.747× |
| span-3-21001 | Fresh | 778.6 → 689.2 | 779.6 → 689.0 | 0.747×, 0.745× |

On the first input, the 96 new Mech observations across contexts took 633.5–701.8 µs. The paired C observations took 949.5–1,002.8 µs. The development control already beat C at the median. Its slowest call took 1,053.4 µs. The two passes do not replace the 21-session release test.

## What still lost

| Pass | Lifetime | Old wins out of 273 | New wins out of 273 | Gains | Losses | Order splits | Intervals covering 1 |
|---|---|---:|---:|---:|---:|---:|---:|
| First | Reused | 172 | 172 | 0 | 0 | 2 | 4 |
| First | Fresh | 193 | 191 | 0 | 2 | 4 | 5 |
| Second | Reused | 171 | 172 | 2 | 1 | 4 | 5 |
| Second | Fresh | 191 | 190 | 0 | 1 | 4 | 6 |

The only repeated change from a lower to a higher median than libdeflate was fresh `prefix-natural-8192`. Mech moved from 56.20 to 58.87 µs and from 56.18 to 56.77 µs. C also moved from 58.78 to 55.67 µs and from 58.50 to 56.02 µs. Both builds' intervals include parity in each pass. Neither requested a history pin on this input. This remains open. Two other losses occurred in one pass each, fresh `nci` at 131,073 bytes and reused `prefix-natural-32767`.

In 16 of 546 input and lifetime pairs, B's lower Mech/C bound exceeded A's upper bound in both passes. In 86 pairs the new Mech median increased in both visit halves of both passes. The [complete rows](review/changes.csv) record these flags, baseline variation and all other outcomes. This change addresses a specific source of wasted work. It has no demonstrated overall speed advantage.

The 12 inputs in the 131,073-byte size sweep changed by factors of 1.0028 and 0.9979 with reuse, and 1.0027 and 0.9991 fresh, using ratios of summed medians. Compare the [previous schedules](../followup/README.md), which cost roughly 17% and 9% extra with reuse. The 1 MiB sweep retained 11/12 wins in each pass under each policy. Only 2/24 generated cases beat libdeflate under each policy in each pass. They are exposed development data.

## Why the compiler starts less work

A scan can stop inside a larger borrowed array. The old code compared the array length to the minimum span for parallel history preparation. The [compiler change](https://github.com/mech-lang/mech/commit/b61861e727b2259af8b73b4e7a6768d4d319e1ff) compares the smaller of the array length and the scan endpoint with the same threshold. The pin, when used, still carries the full loan for identity checking. The original serial scan and resource checks remain available. No new size cutoffs, content tests or codec changes enter the program.

The [diagnostic](runs/check_extents.py) counted calls to the optional history pin in the first three pages of a separate, instrumented build. On the failing input, requests went from 49, 94 and 0 to zero in all three pages. The [earlier trace](../followup/prior-activity.csv) observed two producers and no eligible probes for this input. A second, generated case went from 38, 11 and 0 to zero. Both versions still requested work across all three pages on 67 other inputs. These are counts of requests, not counts of threads or observed CPU cycles. The [full trace](runs/probes/checks.csv) includes every test. Neither timed worker included the observer.

## Controls and scope

* The M1 control used the Level 6 object from the [completed campaign](../qualification/README.md). Recompiling the prior source through the development driver reproduced the exact object. The new [source and decoded builds](runs/emit-both.log) agreed byte for byte. The checked Cranelift emitter used the same source, configuration, numerical limits and catalog. The old and new [worker records](components) retain the same host, Level 12, allocator and libdeflate inputs. They are development component links. The archive used for the release verdict remains unchanged.
* The [plan](runs/PLAN.md) used the 249 Level 6 cases outside the whole-file panel and 24 exposed, deterministic [transfer tests](runs/data.py). Their [expected streams](runs/answers.json) were recorded from the old worker and libdeflate with independent inflation before candidate timing. Across both builds and both libraries, 2,184 before/after stream checks covered bytes, prefix, inflation, capacity and output identity. The [guard receipts](components/B/guards.json) cover the public consumer and the work-limit failure. This is a development comparison on one shared Apple M1. Background system activity and brief progress checks remained possible. No other build or upload ran during collection.
* Two independent order seeds were fixed in advance. Each pass used A–B–B–A visits, two visits per build, 12 balanced rounds per visit. A denotes the previous compiler, B the change. Each case includes fresh and reused calls in both orders against libdeflate. [First](runs/first-report/cases.csv) and [second](runs/second-report/cases.csv) retain every measurement summary. [Raw pass one](runs/first/raw) and [pass two](runs/second/raw) include every batch. The separate [identical-worker check](runs/control.csv) covers the original 249 inputs.
* [Changes](review/changes.csv), [group summaries](review/groups.csv) and [exceptions](review/exceptions.csv) include both passes. A flag covers any higher Mech median versus the control, a loss or tie against C, a visit or order split, or an interval spanning parity. The individual intervals describe Mech/C within a visit schedule. Their separation is a diagnostic, with no simultaneous statistical decision for the compiler change. The [affected blocks](review/suppressed.csv) include individual order, time and batch count.
* [Source counts](loc.csv) use the campaign counter. This change adds five net nonblank compiler lines, two excluding comments. The runtime, codec, shared libraries, settings and generated binding have zero additional lines. Tools, diagnostic copies and replay code are separate. The [first driver compile error](runs/base1/build.log), the [corrected command](runs/base2/command), and [previous rejected schedules](../followup/README.md) remain visible. [Artifact hashes](artifacts.csv) identify local binaries excluded from the packet.

## Reproduce the results

Run in this directory with Python 3.14. Use the same clean benchmarks checkout at `358964e12fb154b75bcf5fa92ab273cdb0eeca4f`, brief and staged Level 6 inputs as the [campaign replay](../qualification/README.md#replay-without-retiming). Use the digest of SHA256SUMS from an independently trusted copy of this commit and a new output directory.

~~~sh
python3 -B replay.py "$EXPECTED" "$Q/integrity-1217" "$BRIEF" "$LEVEL6" "$OUT"
~~~

The replay checks the inventory, worker hashes, retained stream receipts, input generator, schedule and raw batches. It reconstructs all 1,092 lifetime rows and compares every report byte for byte. The original machine's development paths are preserved in the build commands. Rebuilding requires the matching checkout, reference files, Rust dependency graph and link inputs. The [emitter](runs/emit.rs), [rebuild command](runs/build1/step-0.json), [link driver](runs/link.py) and [study](runs/study.py) record the procedure. The [reviewer packet](../reviewer/README.md) belongs only to the earlier archive. A new release candidate requires its own qualification and independent draw.

