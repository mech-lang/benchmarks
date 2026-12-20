# Removing the Level 6 phase name cost two fixture wins in each run

| M1 fixtures | L6 reuse | L6 fresh | L12 reuse | L12 fresh | Mech slower / 324 | C slower / 324 |
|---|---:|---:|---:|---:|---:|---:|
| Default 17 | 49/81 | 58/81 | 3/81 | 7/81 | 324 | 172 |
| Tuned 17 | 72/81 | 81/81 | 76/81 | 81/81 | — | — |
| Reuse comparisons | 72/81 | 80/81 | 76/81 | 81/81 | 219 | 177 |
| Scalar choices on all phases | 71/81 | 80/81 | 77/81 | 81/81 | 202 | 166 |
| Both changes | 71/81 | 80/81 | 76/81 | 81/81 | 210 | 150 |

All changes are relative to tuned 17. Each of the two [planned builds](../BUILD-22-choices.md) lost reused natural 8 KiB. Applying the existing select pass to all phases also lost fresh heldout-window-32768. Combining both changes instead lost fresh natural 8 KiB. Neither recovered a Level 6 miss. Level 12 reused natural 1 KiB passed once by 97 ns, even though the very same program object lost on the identical Reymont prefix. The Level 12 code is unchanged. Keep the original setting for now.

| Case and lifetime | Tuned 17 | All phases | Both changes |
|---|---:|---:|---:|
| L6 natural 1 KiB reuse | 12.741 / 10.132 | 13.220 / 10.073 | 13.059 / 10.136 |
| L6 Reymont 1 KiB reuse | 12.762 / 10.128 | 13.313 / 10.201 | 13.042 / 10.123 |
| L6 natural 4 KiB reuse | 24.753 / 24.310 | 25.205 / 24.318 | 25.616 / 24.292 |
| L6 natural 8 KiB reuse | 54.785 / 57.104 | 58.347 / 54.236 | 55.549 / 54.708 |
| L6 natural 8 KiB fresh | 58.764 / 62.639 | 59.827 / 61.306 | 60.812 / 59.812 |
| L6 heldout window 32 KiB fresh | 361.896 / 368.688 | 367.354 / 365.146 | 365.875 / 374.375 |
| L12 natural 1 KiB reuse | 57.220 / 56.174 | 56.145 / 56.242 | 56.655 / 56.024 |
| L12 Reymont 1 KiB reuse | 57.184 / 55.930 | 56.812 / 56.228 | 57.026 / 56.155 |

Times are Mech / C in µs. [All 328 rows](all.csv) include both peers, policies, process CPU, threads, alternating controls and every change from the same tuned reference. [Totals](totals.csv) include 129,480 calls per role. With reuse, all phases took 5.308 s elapsed and 5.314 s CPU on Mech, 7.751 s and 7.747 s on C. Both changes took 5.309 s and 5.319 s on Mech, 7.749 s and 7.745 s on C. Mech used up to four threads at Level 6 and one at Level 12. C used one. The protocol's batch sizes weight those totals.

[First](../check22-choices/m1/) and [second](../check22-relations+choices/m1/) raw runs replayed in fresh directories to identical ledgers. Both linked archives passed the shared-context, capacity, denial, lease and public consumer tests. Both used the [same compiler](../BUILD-22.md) on Apple M1, macOS 27.2.1, Apple Clang 17.0.0 and Rust 1.96.0-nightly. Neither changed the runtime or Mech source. These development trials do not update [Silesia results](../../../history-workers/comparison-17/findings.md).
