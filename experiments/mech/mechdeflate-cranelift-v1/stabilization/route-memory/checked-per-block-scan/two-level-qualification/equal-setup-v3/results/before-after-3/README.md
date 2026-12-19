# Candidate 3 lost 23 of 372 comparisons on Apple M1

| Level | Panel | Reused before | Reused after | Fresh before | Fresh after |
|---|---|---:|---:|---:|---:|
| 6 | Fixtures | 69/81 | 69/81 | 79/81 | 80/81 |
| 6 | Silesia | 12/12 | 10/12 | 12/12 | 10/12 |
| 12 | Fixtures | 76/81 | 76/81 | 81/81 | 81/81 |
| 12 | Silesia | 12/12 | 11/12 | 12/12 | 12/12 |

[All elapsed and CPU times, threads, verdicts and deltas](comparison.csv) · [Process totals](totals.csv) · [Raw batches](../m1-native3/raw.txt) · [Build and protocol](../../call-profiles/native3/PLAN.md)

Both columns use the tuned settings with the same matched setup protocol. Every output matched the pinned stream before and after timing. The schema-only default failed a proof during compilation and has no timing. The comparison includes all compiler changes through 9bea93bc1c. It cannot establish the contribution of a single pass.

Level 6 with reuse fell from 222 to 149 ns for eight literals. The peer took 15 ns. Empty fell from 503 to 377 ns, with both peers unusually slow in that first case. Alternating lengths improved from 1,302 to 382 ns, still 46% above the fixed-length mean. Level 12 alternating lengths fell from 5,285 to 4,232 ns, 29% below its mean. From 128 through 1,024 bytes, reused results stayed at 6/10 for Level 6 and 8/10 for Level 12.

With three workers and a caller, reused Level 6 mr rose from 91 to 148 ms and samba from 160 to 175 ms. Both files lost under both setup policies. Fresh Level 6 gained reymont-prefix-1024 and prefix-natural-1024 and lost prefix-natural-8192. Reused Level 12 mr changed little at 2,314 ms but the peer improved to 2,309 ms. That 0.2% loss counts in full.

| Timed calls including alternating lengths | Elapsed seconds | CPU seconds | Threads | Worker starts |
|---|---:|---:|---:|---:|
| Mech reused | 124.46 | 138.05 | 1–4 | 228 |
| Mech fresh | 124.26 | 137.77 | 1–4 | 228 |
| libdeflate reused | 151.12 | 150.86 | 1 | 0 |
| libdeflate fresh | 151.79 | 151.72 | 1 | 0 |

The [machine record](../../native3.json) covers Apple M1, macOS 27.2.1, Apple clang 17 and rustc nightly 1.96.0. The native evaluator and registry changes from 59c2674407 through 9bea93bc1c added 128 and removed 3 compiler lines, added 248 and removed 23 runtime and binding lines, and added 173 test lines including embedded tests. The functional Mech sources did not change. The build and plan were frozen in 5c7335f44. M3 and independent blind inputs remain untested.
