# Fifteen reused calls remain slower than libdeflate

| Tuned M1 | Reused fixtures | Fresh fixtures | Reused Silesia | Fresh Silesia |
|---|---:|---:|---:|---:|
| Level 6 | 71/81 | 81/81 | 12/12 | 12/12 |
| Level 12 | 76/81 | 81/81 | 12/12 | 12/12 |

With both compressors measured under the same setup policies, [5efed31094](https://github.com/mech-lang/mech/commit/5efed31094) passed 357/372 comparisons, up from 354/372. Default stayed at 117/372, with no full-file wins. The goal remains open. [The scorecard](changes.md) lists every loss and every change in verdict, plus total CPU, elapsed time, thread counts and changing-length controls. [All 48 Silesia timing changes](README.md) and [every measurement](all.csv) include default, tuned and both C peer measurements. Each raw transcript replayed to an identical ledger and report.

## What improved

* With reuse, the Level 6 periodic 1,024-byte fixture fell from 7,644.5 to 6,834.7 ns and passed C at 7,227.8 ns. The 128-byte biased fixture fell from 6,770.1 to 5,493.9 ns. C still finished 186.7 ns sooner. The separate [two-view](../../call-profiles/fixture-check/results15/README.md) and [three-view](../../call-profiles/fixture-check/results16/README.md) trials show how the two successive reductions affected these calls.
* Level 6 natural 8,192 passed under both policies. Reused Mech actually slowed by 368 ns while C slowed by 4,812 ns. Fresh Mech sped up by 2,167 ns and C slowed by 6,132 ns. The reversal with reuse depends on peer variation. The earlier development check lost that comparison.
* Tuned alternating lengths took 0.935× the average fixed-call time with reuse at Level 6 and 0.924× at Level 12. The default Level 6 control took 1.627×. Each of the nine timed short stored calls stayed below 25 ns, though C still finished sooner.

## Regressions and limits

Mech took longer than the preceding tuned build on 98 of 324 fixture comparisons and one of 48 Silesia comparisons. The latter was Level 6 fresh on mozilla. It rose 6.836 ms to 401.092 ms, using 1,394.289 ms process CPU on four threads. The single-threaded C peer took 494.902 ms elapsed. C slowed on 171 fixture comparisons and four full-file comparisons. These are single-run medians, and attributing all changes to the compiler would overstate the evidence.

The remaining losses comprise nine very short stored calls, the 128-byte biased case, the two 1,024-byte text cases at each level and Level 6 natural 4,096. None of the previous 354 wins became losses in this full run. The closest Silesia comparison was Level 12 x-ray with reuse at 0.9884 times the C median.

[Verification and scope](../proof-16/README.md) cover both builds, the different match and window limits, the numeric control and resource checks. The measured compiler retains ordinary Arc ownership. The [manual lifetime experiment](../../call-profiles/fixture-check/results14/README.md) gained no short wins and was dropped. No M3 or blind validation is represented here.
