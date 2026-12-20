# The paired reduction now passes its work proof

The [compiler fix](https://github.com/mech-lang/mech/commit/f245128959) reports the repeating pair as the last loop when a single odd visit finishes the reduction. The [integrated change](https://github.com/mech-lang/mech/commit/0eb5c744e8) matches the tested patch byte for byte. The [previously refused configuration](../declines20/unprofiled-pair.txt) now compiles and the [390 focused tests](../check21-pair/checks/rust.log) passed. The work verifier still requires a real loop and retains its one-activation check. The [ordinary builds](../check21-pair/checks/ordinary-builds.txt) produced identical objects and bindings for both tuned levels, both default levels, and the alternate compressor with a 130 maximum match and 16 KiB window and its serial peer.

**Keep the paired option off.** It failed the same six reused and one fresh Level 12 rows as the control. The [plan](../BUILD-21.md) isolates this option from the two old phase profiles that were incompatible with its code. Neither control nor trial uses them. The normal configuration retains its existing profiles.

| M1 build | L6 reuse | L6 fresh | L12 reuse | L12 fresh |
|---|---:|---:|---:|---:|
| Default 17 | 49/81 | 58/81 | 3/81 | 7/81 |
| Tuned 17 | 72/81 | 81/81 | 76/81 | 81/81 |
| Control without the two profiles | 72/81 | 81/81 | 75/81 | 80/81 |
| Paired with one odd visit | 71/81 | 81/81 | 75/81 | 80/81 |

Times are Mech / C in µs. On the Level 12 text rows with setup reused, the paired option reduced the first Mech median by 3.76 µs versus the control and increased the second by 0.66 µs. The two cases have identical input bytes. The C times also moved. Neither reused row passed.

| L12 fixture | Policy | Tuned 17 | Control | Paired |
|---|---|---:|---:|---:|
| reymont-prefix-1024 | reuse | 57.18 / 55.93 | 59.11 / 56.40 | 55.35 / 52.65 |
| reymont-prefix-1024 | fresh | 57.39 / 60.79 | 59.04 / 60.89 | 55.64 / 56.86 |
| prefix-natural-1024 | reuse | 57.22 / 56.17 | 58.64 / 56.14 | 59.30 / 56.04 |
| prefix-natural-1024 | fresh | 57.12 / 60.62 | 59.00 / 60.83 | 58.96 / 60.06 |
| 16384-distribution-change | reuse | 481.40 / 490.58 | 503.25 / 491.02 | 487.50 / 463.50 |
| 16384-distribution-change | fresh | 483.83 / 502.67 | 523.08 / 503.71 | 504.02 / 467.88 |

Relative to tuned 17, the two distribution-change rows flipped to losses. Level 6 also lost prefix-natural-8192 reused, with Mech at 53.69 µs versus 54.78 µs previously and C at 53.19 versus 57.10 µs. The Level 6 object was untouched. No comparison turned into a win. Across all 324 fixtures Mech took longer on 135 rows and C on 143. On the 162 Level 12 comparisons against the control, Mech took longer on 52 rows and C on 70.

[Every measurement and change](all.csv) includes the four alternating controls, both elapsed and CPU times, and both thread counts. Positive changes mean longer times. [Totals](totals.csv) cover 129,480 calls per role. For paired reuse, Mech recorded 5.517 s elapsed and 5.526 s process CPU using up to four threads, C recorded 7.832 and 7.827 s on one thread. The [trial](../check21-pair/m1/) ran once with the [pinned](../check21-pair/pin.json) Apple M1, macOS 27.2.1, Clang 17 and Rust 1.96.0-nightly ec818fda3. Independent replay matched the original ledger byte for byte.

This was a fixture screen. The [last full M1 result](../../../history-workers/comparison-17/findings.md) remains 358/372 with 14 reused losses. The new compiler emitted the same normal programs but no fresh full qualification, M3 measurement or blind validation is claimed.
