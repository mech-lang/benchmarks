# Development controls on Apple M1

These are exposed cases. A/B uses the candidate divided by the control. Ratios to C use libdeflate 1.26. A ratio below one is favorable. The four visits run A, B, B, A with the case traversal reversed in the last two. Each visit measures both implementations under each context policy. Read early and late ratios, C/C, the same-build controls, regressions and flipped wins together. No bias is subtracted. Only the final relocated archive can qualify.

## Replay

Use Python 3.14 on the review machine. Obtain the SHA-256 of SHA256SUMS from the pinned Git revision. BRIEF contains the supplied pinned input generator, comparisons and draws. LEVEL6 is the prepared reference stage and OUT must be absent.

~~~sh
python3 -B check-package.py "$EXPECTED" "$BRIEF" "$LEVEL6" "$OUT"
~~~

This checks the packet inventory and each raw file. It then recomputes all 24 development comparisons, including the 1,000-resample intervals, directly from the recorded workers, plans and blocks. Replaying uses the original version of the reader saved with each plan. It does not rebuild any benchmark or remeasure a failed case. The 7,444 lifetime rows contain many overlaps. Files in audit and changes record development commands and experiments, including discarded patches. They depend on the original local checkout layout. Use the separate finish/campaign runner for clean builds.

## Decisions

* v1 covers reversed reads, unweighted placement, deferred setup and reservation. Reversing the first read gave no repeatable gain. Dropping placement weights hurt the solve. The search and packed cost path consume most samples on the mixed 28,000-byte inputs. A changed cost calculation, cache proof and arithmetic slot encoding all failed admission. The latter exceeded the work allowance by 94,725,035,345 units. No proof requirement or budget changed.
* v2 isolates the private ownership scan. Bounding cleanup by the largest occupied inline slot cut the median of tiny Level 6 case ratios by 9.3% with reuse and 1.9% fresh. Moving construction was slower and is excluded. Tiny overhead remains. See the per-input cases in each tables directory.
* v3 schedules independent history producers by available full windows. A competing index can complete without a history access. The scheduler defers setup on this path, starts immediately beyond the possible competing range and retains serial fallback. At 1 MiB reused, the direct control moved from 6 to 10 lower medians out of 12 and the ratio of sums fell from 1.263 to 0.898. One byte later the ratio moved from 0.881 to 0.882. Logs and activity counters describe diagnostic builds only.
* Forcing the index required a bounded proof. Serial and parallel versions of the legal diagnostic agreed with one another. They differed from the required output in 55 cases despite valid decoding. The parser substitution is excluded. See divergent.csv. The separate failure trials exercised 492 streams.
* v4 changes only sparse publication or only stripe span. Advancing the output position by the presence bit lets the producer avoid a branch on every inactive head. Publication is bounded, and a full row still replaces the sparse list on overflow. At 1 MiB reused its median B/A was 0.974 and it beat C on 11 files. One byte higher it was 0.932 and beat C on 10. The longer stripe regressed both sides of this boundary. There is no basis to claim all files are faster.
* v5 isolates prefetch under equal placement settings. Initially a refusal test succeeded at the old boundary minus one. The observed work minimum decreased from 1,560,493,922,482,040 to 1,560,493,921,882,031. The previous-result check passed immediately below this new minimum. At 28,000 bytes the isolated timing ratio was 1.0002 in both policies, and the joint change lost about 6.5% against production placement. Neither change ships.

## Separate earlier results

The development gate in preliminary.csv includes auxiliary short controls. Of the original five fixtures, 29 of 30 crossed scores were favorable. Distribution change at 16,384 bytes was 0.324791% slower in session 1 forward and one leg lost. All six x-ray scores were favorable. The release schedule rechecks them with the new build. The public rehearsal used the published archive and overlapped an unrelated compiler build. Keep all forward misses and the x-ray direct miss. A report formatting error after collection was repaired by reading the same pinned observations. See public-load.txt, public-rehearsal.json and the raw logs.

The December 13 individual-call run was rejected with 312,164 zero readings. No individual timing was repaired, discarded or carried into the v2 qualification. Keep the original published mixed sample (15 of 24 slower medians) separate from the independent audit (16 of 24).
