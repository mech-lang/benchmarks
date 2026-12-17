# Level 12 fixture timing integrity on December 17

**Development evidence. The December 13 release remains rejected.** This is the original rejected archive under a new timer. It is not a qualification of the later optimization experiments.

## Which comparison ran

The retained two-level archive has SHA-256 `afcd2e8cb27db71be3dc1cc07188ef45fa26b0429df63caf42f65aa5c289a71c`. The worker manifest in `pilot/v2c/binding.json` binds that archive, the earlier F control, Roc and libdeflate 1.26 to the new workers. The control changes slots between legs. The manifest also lists the build commands, inputs and link maps. All four workers produced the same 81 outputs as their predecessors. The independent C stream can differ from Mech.

The frozen plan has SHA-256 `77d32ec388c96f6014ca9ab59164e77d0a4c3ac3410f1386eb348605f15d93e4`. It pins the scheduled fixture specifications and includes the worker hashes. The named protocol is `mechdeflate.level12.fixture-batch.v2`. Use the instructions in [release-closeout](../release-closeout/README.md) and [the diagnostic commands](../release-closeout/panels/README.md) to collect a new run in a fresh directory. The raw reader below only replays this frozen capture. A different experiment needs its own plan.

## Why the old run failed

The clock advances in steps of 125/3 ns. When both reads land on the same tick a real operation can produce a zero. Averaging those readings does not repair the individual observations. The 312,164 old zeros remain failures. The F control contributed 164,433 and Roc 147,731. The old raw records were unavailable from the session directory. The audit verdict, its failed scores and the 72 affected groups are retained in `prior/`. The old rejection rule also ran against a controlled zero.

Each new measured interval encloses 512 real calls for inputs below 8 bytes, 64 calls through 1,024 bytes, or one call for larger inputs. All four actors do equal counts. The worker validates every output after the interval and releases its owners. Every call's output must remain live until the batch ends. The batch memory footprint and cache behavior can differ from a sequence of individually timed calls. Keep the results separate. The public compressor uses a retained context and C creates a compressor per call in this historical policy. See the separate matched-lifetime panels for the equal-setup question.

## Outcome

| Session | Forward lower out of 81 | Reverse lower out of 81 | Forward leg misses | Reverse leg misses |
| --- | ---: | ---: | ---: | ---: |
| 1 | 78 | 78 | 6 | 4 |
| 2 | 79 | 78 | 3 | 6 |
| 3 | 78 | 77 | 7 | 6 |

* All 5,895,936 measured calls were accounted for in 186,624 strictly positive elapsed intervals. Each of the 72 previously affected actor groups now contains 48 positive intervals. The shortest intervals in ticks were 194 for F, 199 for Roc, 1,432 for the retained archive and 1,719 for C. These minima describe batches.
* The crossed score uses the mean of the two leg means of log ratios. The reader reports `100 * expm1(mean)` in percent. A negative value favors Mech. The independent calculation matched all 486 paired fixture scores with an absolute tolerance of 1e-10 percentage points. The sign checks use the actual scores.
* 468 scores favored Mech. The 18 misses comprise six for `prefix-random-33027`, six for `prefix-random-4096`, five for `16384-distribution-change` and one for `prefix-random-8192`. There were 32 separate leg misses. Fifteen paired misses repeated at the same coordinates and three moved to new coordinates. Three earlier misses no longer appeared there. Each case, session and order is listed in [the comparison](prior-and-new.csv).
* The 72 Silesia comparisons are outside this rehearsal. This includes the four previous `x-ray` misses. There is no 558-comparison verdict here.

## Portable verification

From this folder, use Python 3.10 or newer. No native workers, dependencies or network access are needed to recount the recorded clocks.

```bash
set -eu
shasum -a 256 -c clocks.sha256
out=$(mktemp -d)
tar -xzf clocks.tar.gz -C "$out"
python3 -B -O recount.py "$out/clock-v2-frozen"
```

The reader checks the plan, raw digests, role assignment, batch counts, current actor permutation, startup and ownership replies, tick arithmetic and the score table. This independently verifies recorded data. Directly exercising worker output checks requires a native rebuild. The packet also retains the earlier pilot and failed initial rehearsal. The initial secondary tally treated a final ownership acknowledgement as a timed record and stopped after one leg. That leg was checked independently and excluded from the new run. The full schedule began again with a frozen corrected tally.

For the native negative controls, run these commands in `release-closeout` with `OUT` set to the extraction directory.

```bash
python3 -B -O -m batch_v2.test_protocol "$OUT/clock-v2-frozen/session-1/forward-A/fixtures/empty" 0
python3 -B -O -m panels.test_clock
```

The complete package tamper suite still requires a full release campaign. No fixture-only result can substitute for that gate.
