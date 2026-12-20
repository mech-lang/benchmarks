# The host trial reduced the short median by 1.63 ns

| M1 trial | L6 reuse | L6 fresh | L12 reuse | L12 fresh | Short Mech median | Short C median |
|---|---:|---:|---:|---:|---:|---:|
| Default 17 | 49/81 | 58/81 | 3/81 | 7/81 | 151.77 ns | 15.99 ns |
| Tuned 17 | 72/81 | 81/81 | 76/81 | 81/81 | 24.09 ns | 15.91 ns |
| check18 | 72/81 | 81/81 | 76/81 | 81/81 | 22.46 ns | 15.95 ns |
| check18b | 69/81 | 79/81 | 76/81 | 81/81 | 23.48 ns | 16.48 ns |

All nine short reused calls still lost. The median covers the six Level 6 fixtures up to eight bytes and three Level 12 fixtures up to seven bytes. The [first trial](../BUILD-18.md) combined direct packed stores, port binding and a scalar debit. It kept the same pass set as tuned 17, with longer Mech times on 161 of 324 fixture comparisons and longer C times on 162. The first Level 6 empty measurement rose from 22.95 to 48.14 ns on Mech and from 13.83 to 36.42 ns on C. Its Level 12 counterpart took 22.42 and 13.83 ns. Keep the first call in all scores.

The C11 header trial lost five more Level 6 rows. Reuse lost 128-biased-dynamic, prefix-natural-8192 and prefix-natural-33027. Fresh lost reymont-prefix-1024 and prefix-natural-8192. Mech took longer than tuned 17 on 219 rows and C on 138. The measured gain does not justify introducing the extra ABI and header coupling. Neither trial is a release candidate.

[All 328 comparisons](all.csv) include each fixture and control, the times and CPU of both peers and both changes from tuned 17. Positive changes mean longer times. [Raw totals](totals.csv) include 129,480 calls per role. On check18 reused Mech recorded 5.312 s elapsed and 5.321 s process CPU with up to four threads, C recorded 7.760 s and 7.757 s with one. Check18b recorded 5.318 s and 5.326 s on Mech, 7.714 s and 7.710 s on C. These sums weight the protocol's batch counts. They do not determine passing.

The [control](../check18/m1/) and [header](../check18b/m1/) transcripts were replayed in separate directories with byte-identical ledgers. Both trials passed the [C and C++ checks](../slot.c), consumer, capacity, denial, lease and concurrent-call tests. The [pin](../check18/pin.json) records Apple M1, macOS 27.2.1, Apple Clang 17.0.0 and Rust 1.96.0-nightly ec818fda3. These are fixture screens only. The [full results](../../../history-workers/comparison-17/findings.md) are unchanged.
