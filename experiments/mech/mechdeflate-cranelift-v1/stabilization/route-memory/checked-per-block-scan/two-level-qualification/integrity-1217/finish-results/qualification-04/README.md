# MechDeflate M1 qualification 04 · 18 December 2026

**[The release verifier accepted one two-level archive](verdict.json).** It exited 0 twice with the same output. Level 6 passed 186 of 186 simultaneous bounds. Level 12 passed 558 of 558 paired scores. The two other timing protocols still have losses. Independent confirmation on new inputs is pending.

| Decision | Level 6 | Level 12 |
|---|---:|---:|
| Formal comparison with libdeflate | [186/186](level6-bounds.csv) | [558/558](level12-paired.csv) |
| Original warmed fixtures, forward | 80/81 | 79/81 |
| Original warmed fixtures, reverse | 81/81 | 81/81 |
| Original direct fixtures | 65/81 | 70/81 |
| Original direct full files | 12/12 | 12/12 |
| Both compressors fresh, fixture medians | 78/81 | 81/81 |
| Both compressors reused, fixture medians | 69/81 | 76/81 |
| Both compressors fresh, full-file medians | 12/12 | 12/12 |
| Both compressors reused, full-file medians | 12/12 | 12/12 |

Ratios in this report divide Mech time by libdeflate time. Lower is better. [All decisions and primary misses](counts.txt) · [19 phase exits and pins](pins.json) · [Schedule and archive commitment published before timing](../reviewer-04/README.md)

## What changed in the compiler

The [prior archive](../qualification/README.md) failed both directions of one Level 6 case. The [compiler change](https://github.com/mech-lang/mech/commit/b61861e727b2259af8b73b4e7a6768d4d319e1ff) checks the smaller of the buffer length and the logical end of a scan before scheduling parallel history preparation. A short scan of a large borrowed buffer can now avoid that work. The runtime still gets the full buffer for identity checks. The guard uses runtime lengths and the existing threshold. It has no input-specific constants or content tests.

The [controlled experiment](../extent/README.md) compared the change with the previous compiler on two passes over 273 inputs, including an independent example of the same behavior. The new qualification rebuilt that revision from clean sources. The two generated object hashes match the development build. The Level 12 object is identical to the prior qualification's. The [two follow-up experiments](../regression/README.md) did not establish a benefit and were left out. Their source diffs, tests and results remain available.

| Level 6 simultaneous upper bounds | Prior forward | New forward | Prior reverse | New reverse |
|---|---:|---:|---:|---:|
| heldout-mixed-131073 | 1.07593 | 0.69177 | 1.07387 | 0.69645 |
| prefix-natural-8192 | 0.96233 | 0.96502 | 0.96264 | 0.97357 |

On the first case all 21 sessions in each direction favored Mech. Matched Mech medians fell by 14.9% with reuse and 14.4% fresh between campaigns. Cross-campaign differences are descriptive. The controlled experiment isolates the compiler change.

### The 8 KiB question

The second case still loses with matched lifetimes. With fresh contexts its median was 57.236 µs against 55.125 µs, a ratio of 1.0383 with a descriptive interval of 0.9968–1.0949. In the prior campaign those times were 57.035 and 56.861 µs. Mech time increased 0.35% and libdeflate time decreased 3.05%. With reuse this run gave 1.0539 with interval 1.0146–1.1126. Both cases also lost in the prior campaign. The [direct compiler comparison](../regression/cold-history.csv) gave 0.9953 for new over old with interval 0.9850–1.0108. We cannot attribute this gap to the scan change or claim the matched gap is fixed.

## Formal acceptance

The [precommitted plan](../../finish/PLAN.md) fixes the two decisions separately. The release used the same relocated library throughout. The timing protocol predates this fix.

* Level 6 covers 81 fixtures and 12 full files, each in two directions. Across 21 sessions that yields 3,906 observations and 7,812 timed blocks. The third-largest session ratio is the simultaneous upper bound. The joint coverage lower bound is 95.8847%. The largest upper bound was 0.988919 on heldout-window-32768 forward. [Session-level variation](level6-spread.csv)
* Level 12 repeats the 186 comparisons in three sessions. Each score averages the two legs on a log scale. The closest pair was 0.992113 on prefix-random-33027 in session 3 forward. The [five earlier fixture failures](level12-previous.csv) passed 30/30 and x-ray passed 6/6.
* [Individual legs](level12-legs.csv) favored the archive 1,115/1,116 times. Session 2 reverse on 16384-distribution-change gave 0.982576× for leg A and 1.000928× for leg B. The pair gave 0.991710×. The leg ratios use paired block logs. Dividing the two separately reported median nanosecond values can give a different ordering. [All actors' individual misses](all-actor-leg-misses.csv)
* The v2 fixture protocol recorded 5,895,936 timed calls in positive-duration batches across the four actors. It measures whole intervals and divides by the invocation count for scoring. The timer records each batch as a unit. The December 13 rejection with 312,164 zero-duration observations remains separate.
* All 41 deliberate corruptions failed verification. The unmodified test, both verifications and the independent recount agreed. The release verdict SHA-256 is `7126513e7a666465e670b149a72a84c9c3cd0cd13d6efd1b57b7233a9e15a42e`.

## Separate timing results

[Original protocol](public.json) repeats the original integration and setup costs. Three forward warmed misses remained. Level 6 lost on prefix-natural-8192 at 1.011191×. Level 12 lost on 16384-distribution-change at 1.000727× and prefix-random-16384 at 1.001176×. The earlier qualification had 81/81 in every warmed traversal. All 27 direct fixture misses are in the linked file. Full-file direct calls are individual observations. This attempt did not reproduce the complete warmed sweep.

[Matched lifetime results](groups.csv) compare like lifetimes in A–B–B–A order. A is the retained development control, B is this candidate. Each worker also runs libdeflate. The second half reverses traversal. The intervals resample entire paired blocks within visit and order 1,000 times. These are descriptive and have no familywise adjustment.

| Matched fixtures | Median wins | Mech first | C first | Upper below one |
|---|---:|---:|---:|---:|
| Level 6 reused | 69 | 69 | 69 | 69 |
| Level 6 fresh | 78 | 78 | 78 | 78 |
| Level 12 reused | 76 | 76 | 76 | 76 |
| Level 12 fresh | 81 | 81 | 80 | 80 |

Each fixture cell has denominator 81. All 12 full files favored B in both orders and by interval in every level and lifetime. On 16384-distribution-change, Level 12 fresh gave 0.9935 overall, 0.9682 with Mech first, 1.0353 with C first and interval 0.9508–1.0183. The result also split by visit.

The [matched ledger](ledger.csv) retains all 619 rows twice, including repeated inputs in different panels. It contains 865 lower medians, 373 higher medians, zero ties, 51 order splits, 22 visit splits and 61 intervals touching or crossing parity. These categories overlap. [All flagged cases](exceptions.csv) include comparisons to the control and earlier audit. The [comparison with qualification 03](changes-from-03.csv) joins by full input and prefix identity, capacity, lifetime and panel. All 372 primary decisions were unchanged, including 20 losses. Across the additional diagnostics, 17 previous wins became losses and five previous losses became wins. Separate sessions do not establish cause.

At exactly 1 MiB, Level 6 beat libdeflate on 11 of 12 size-sweep inputs under each policy, versus 6 of 12 for A. The remaining case was x-ray at about 1.022× in both. The ratios of summed medians fell from 1.260 to 0.859 with reuse and from 1.259 to 0.858 fresh. [All sizes, control changes and C/C ratios](panel-contrasts.csv)

The exposed Level 12 mixed distributions remain difficult. On the 14,000-byte contrast panel B won 51/64 reused and 58/64 fresh. At 28,000 bytes it won 1/64 under each policy. Of [16 controlled conditions](contrast.csv), six had the fifteenth ordered ratio below one, eight had the second above one and two straddled parity. The known draws are development data. [Reviewer instructions](../reviewer-04/README.md) require new files, a separately pinned manifest and reference outputs before confirmation.

## Correctness, limits and cost

The clean build passed 231 distinct compiler tests. The independent probes used the exact CLI and catalog, including 60 production pricing cases in each of the source and decoded forms. Absent-guard and disconnected-deferral builds were rejected, as were all eight coherent changes to package inputs. The functional suite covered 252 production invocations and three concurrent streams. Before and after matched timing, each worker checked 619 entries against the expected streams and 415 additional inputs per level. The Level 6 fixture streams totaled 2,555,263 bytes for Mech and 2,555,922 for libdeflate. Each full-file total was 67,509,984 bytes.

The work boundary was 1,560,493,922,482,040 for the 200,003-byte Level 12 consumer. One unit less failed and preserved the previous result. The boundary, its upper neighbor and the original limit of 1,560,493,937,669,909 succeeded. Recorded native stack budgets were 57,440 and 11,856 bytes for Levels 6 and 12. [Isolated cold times and peak RSS](cold.csv) show the memory tradeoff. Median peak RSS for Level 6 with reuse on full files was 41,975,808 bytes for Mech and 17,899,520 for libdeflate.

[Line counts](lines.csv) compare changed sources with Mech 7ad9e1eaaf and benchmarks 60bd6b345. The generated comparison uses the retained two-level archive e7d2b38ab8. Its Rust binding and C header matched byte for byte.

| Category | Net nonblank | Net noncomment |
|---|---:|---:|
| Codec, shared library, configuration and generated bindings, each | 0 | 0 |
| Compiler | +6 | +3 |
| Runtime | +58 | +39 |
| Tests | +598 | +594 |
| Benchmark harness | +2,109 | +2,083 |

The scan change alone adds five nonblank and two noncomment compiler lines relative to qualification 03. [Separate evidence tools](review-lines.csv) never enter the compiled library.

## Reproduction

* Apple M1 Mac mini, 8 GB, arm64 macOS 27.2.1 build 26B131, Python 3.14.6, Rust nightly 2026-03-03, offline single-job build. One timed job ran at a time. A shared desktop, occasional status reads and background services remained active. The archive preserves the pre-run load samples, phase transcripts and build memory log. No observation was removed or corrected for load.
* [Compiler](https://github.com/mech-lang/mech/commit/b61861e727b2259af8b73b4e7a6768d4d319e1ff) · [Benchmark checkout](https://github.com/mech-lang/benchmarks/commit/358964e12fb154b75bcf5fa92ab273cdb0eeca4f) · [Precollection identity](freeze.json)
* Compiler executable SHA-256 `4cf5b2385f067ec4da791fd268856411c6a49b77d53c20f4a66179593604b78d`
* Two-level library SHA-256 `509ea9b2a34d1dd739431d42ac65291da8a05fee81a2b3409ea967f74f2f70c2`
* Challenge identity SHA-256 `8d09269b71d94cc25d016eae08a56fc3e792f98b82199a2310bd2c9888cd657e`

### Replay without retiming

Use Python 3.14 with the exact clean benchmarks checkout at 358964e12f. Set BENCH to that checkout and BRIEF to the original assignment directory containing comparisons.csv, draws.json, inputs.py and history. Set CORPUS to the verified Silesia files. LEVEL6 and OUT must be new absolute paths. Get EXPECTED, the digest of this folder's SHA256SUMS, from the [parent record](../README.md#pins-for-replay) at a trusted revision. Run from this directory.

~~~sh
X="$BENCH/experiments/mech/mechdeflate-cranelift-v1"
Q="$X/stabilization/route-memory/checked-per-block-scan/two-level-qualification"
python3 -B "$X/level6-m1/final-parallel/replay.py" "$CORPUS" "$LEVEL6"
python3 -B replay.py "$EXPECTED" "$Q/integrity-1217" "$BRIEF" "$LEVEL6" "$OUT"
python3 -B test_receipts.py "$OUT"
python3 -B check_counts.py "$OUT" > "$OUT/recount.txt"
cmp counts.txt "$OUT/recount.txt"
~~~

Replay authenticates [25,924 records](files.csv) in nine raw bundles, checks the phase transcripts and verdicts, and recomputes the formal ledger, matched and original tables. Eleven negative controls exercise missing, swapped, duplicated or altered records on temporary copies. Link maps are checked while streaming. Use `--maps` to retain them. On the original M1, adding `--host` followed by the absolute qualification directory also re-executes the release verifier against the retained binaries.

For an independent build, follow the [plan](../../finish/PLAN.md) and [campaign](../../finish/campaign) with the original qualification prerequisites. The archived audit/config-04 and audit/run-04 identify the exact paths and commands. Use new paths and new records for any further attempt. The review bundles contain measurements and build identities. The original binaries, corpus and independent review inputs remain separate.
