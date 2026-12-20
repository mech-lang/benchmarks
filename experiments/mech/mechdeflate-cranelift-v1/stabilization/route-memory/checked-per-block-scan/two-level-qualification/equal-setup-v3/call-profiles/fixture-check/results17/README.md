# Exact range capacity closed one Level 6 gap on M1

| Build | Level 6 reuse | Level 6 fresh | Level 12 reuse | Level 12 fresh |
|---|---:|---:|---:|---:|
| Schema-only reference 16 | 49/81 | 58/81 | 3/81 | 7/81 |
| Tuned reference 16 | 71/81 | 81/81 | 76/81 | 81/81 |
| Tuned check17 | 72/81 | 81/81 | 76/81 | 81/81 |

The only verdict change was Level 6 on 128-biased-dynamic with a reused context. Its median fell from 5,493.93 to 5,058.07 ns. Libdeflate rose from 5,307.25 to 5,464.98 ns. The new Mech median is also below the preceding C median. Mech retained all the prior wins. The 14 remaining losses are nine short stored cases, four 1,024-byte text cases and the 4,096-byte natural prefix.

| Level 6 case | Setup | Mech ns | Change | C ns | Change |
|---|---|---:|---:|---:|---:|
| 128-biased-dynamic | reuse | 5,058.07 | −435.86 | 5,464.98 | +157.72 |
| 128-biased-dynamic | fresh | 5,548.06 | −449.97 | 9,292.00 | +158.88 |
| prefix-periodic-1024 | reuse | 6,359.53 | −475.15 | 7,698.24 | +470.42 |
| prefix-periodic-1024 | fresh | 6,827.27 | −430.77 | 11,449.58 | +487.89 |
| prefix-natural-1024 | reuse | 12,885.10 | −13.42 | 10,159.94 | +78.61 |
| reymont-prefix-1024 | reuse | 12,748.66 | −183.47 | 9,837.39 | −196.90 |
| prefix-natural-4096 | reuse | 25,071.43 | −1,181.57 | 24,562.50 | −806.50 |

[All 328 paired results](all.csv) include both references, all increases and decreases, all changing-length controls, per-call process CPU, elapsed times, and thread counts. Changes are relative to the full candidate 16 run. A positive change means slower. Mech took longer on 139 of 324 fixture comparisons. C took longer on 171. Level 6 Mech slowed on 25 reused and 22 fresh calls. Level 12 Mech slowed on 43 reused and 49 fresh calls despite identical program code. Neither peer's time differences can be attributed entirely to the compiler.

Of the 20 Level 6 inputs with [fewer heap requests](../../range-allocations/README.md), 17 improved with reuse and 18 improved with fresh setup. The natural 262,144-byte fixture saved 14 allocations yet regressed by 59.29 and 50.81 µs, respectively. The 1,024-byte text cases had no allocation changes. Alternating lengths cost 0.986 and 1.010 times the average fixed-length calls at Level 6 and 0.994 and 0.986 times at Level 12.

[Totals](totals.csv) include 129,480 calls per peer and policy. Mech used up to four threads. It took 5.322 seconds elapsed and 5.329 seconds process CPU with reuse and 5.363 and 5.370 seconds fresh. C used one thread and took 7.780 and 7.774 seconds with reuse and 8.335 and 8.329 seconds fresh. The [pin](../check17/pin.json) identifies the Apple M1, macOS 27.2.1, Apple Clang 17 and Rust nightly toolchain.

The [compiler change](../check17/changes.patch) added 125 lines and removed five. The linked non-compressor test added 77 lines. Runtime, configuration and Mech sources did not change. [Tests](../check17/checks/) include bytecode, exact budget admission, retries, bounded capacity, concurrency and retained outputs. The [pre-measurement plan](../BUILD-17.md) and [raw transcript](../check17/m1/raw.txt) cover fixtures. The independent replay reproduced the ledger exactly. Regenerate this comparison with `python3 -B compare16.py NEW check17` in the parent directory.
