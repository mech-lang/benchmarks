# The 1 KiB cases improved but both still lost

The [comparison trial](../BUILD-22.md) lost the same 14 reused fixtures as tuned 17 and added one fresh Level 6 loss. Fresh natural 8 KiB finished 7.17 ns behind C, a 0.012% gap. It counts as a loss under the committed rule. This is one M1 development run with no estimate of uncertainty. Keep the published tuning unchanged.

| M1 fixtures | Level 6 reuse | Level 6 fresh | Level 12 reuse | Level 12 fresh |
|---|---:|---:|---:|---:|
| Default 17 | 49/81 | 58/81 | 3/81 | 7/81 |
| Tuned 17 | 72/81 | 81/81 | 76/81 | 81/81 |
| Comparison trial | 72/81 | 80/81 | 76/81 | 81/81 |

| Level 6 case | Setup | Previous Mech / C in µs | Trial Mech / C in µs | Mech change |
|---|---|---:|---:|---:|
| Natural 1 KiB | Reuse | 12.741 / 10.132 | 12.417 / 10.037 | −2.5% |
| Reymont 1 KiB | Reuse | 12.762 / 10.128 | 12.658 / 10.202 | −0.8% |
| Natural 4 KiB | Reuse | 24.753 / 24.310 | 26.071 / 25.074 | +5.3% |
| Natural 8 KiB | Reuse | 54.785 / 57.104 | 55.896 / 57.326 | +2.0% |
| Natural 1 KiB | Fresh | 13.349 / 13.963 | 13.145 / 13.900 | −1.5% |
| Reymont 1 KiB | Fresh | 13.486 / 13.637 | 12.957 / 13.788 | −3.9% |
| Natural 4 KiB | Fresh | 25.330 / 28.408 | 26.366 / 29.515 | +4.1% |
| Natural 8 KiB | Fresh | 58.764 / 62.639 | 60.556 / 60.549 | +3.0% |

[All 328 rows](all.csv) include elapsed time, process CPU, thread count and changes for both peers. Mech got slower on 219 of the 324 fixture rows and C on 177. The first empty call batch took 48.83 ns on Mech and 25.63 ns on C, both well above the previous medians. It stays in the results. The two 1 KiB names use identical bytes. The different timing changes cannot be attributed entirely to the compiler. The [static counts](../check22-relations/counts.csv) show fewer stack operations in the 1 KiB phase and more in the phase used at 4 and 8 KiB.

[Totals](totals.csv) cover 129,480 calls per role. On reuse Mech recorded 5.313 s elapsed and 5.320 s process CPU with up to four threads, C recorded 7.760 s and 7.756 s with one. Fresh totals were 5.346 s and 5.354 s on Mech, 8.316 s and 8.311 s on C. Protocol batch sizes weight these totals. They do not determine the score.

[All 411 Rust tests](../check22-relations/checks/rust.log) selected for the trial passed. The [raw transcript](../check22-relations/m1/) replayed to an identical ledger. The opt-in compiler change adds five lines and removes three, with 64 new test lines and no changes to the runtime or Mech source. The [pin](../check22-relations/pin.json) records an Apple M1 on macOS 27.2.1, Rust 1.96.0-nightly and Apple Clang 17.0.0. This screen did not repeat Silesia. [The most recent full run](../../../history-workers/comparison-17/findings.md) remains the reference.
