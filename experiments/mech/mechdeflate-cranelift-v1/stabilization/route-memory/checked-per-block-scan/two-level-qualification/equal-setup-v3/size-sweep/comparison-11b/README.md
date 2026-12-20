# Level 6 size sweep

| Input bytes | Serial reuse | Threaded reuse | Serial fresh | Threaded fresh |
|---:|---:|---:|---:|---:|
| 65536 | 5/12 | 5/12 | 5/12 | 5/12 |
| 131071 | 4/12 | 4/12 | 4/12 | 4/12 |
| 131072 | 4/12 | 5/12 | 4/12 | 5/12 |
| 131073 | 4/12 | 5/12 | 4/12 | 5/12 |
| 262143 | 5/12 | 8/12 | 5/12 | 8/12 |
| 262144 | 5/12 | 8/12 | 5/12 | 8/12 |
| 262145 | 5/12 | 8/12 | 5/12 | 8/12 |
| 1048575 | 3/12 | 10/12 | 3/12 | 10/12 |
| 1048576 | 3/12 | 11/12 | 3/12 | 11/12 |
| 1048577 | 0/12 | 9/12 | 0/12 | 9/12 |
| All | 38/120 | 73/120 | 38/120 | 73/120 |

[Every elapsed time, process CPU time, thread count and change](all.csv) uses a separate C measurement for each build and setup. Positive differences mean slower execution. Previous times come from qualification 04, column B, on the same bytes and setup policy. The old sampling protocol differs, so changes include run variation and protocol effects.

Totals cover all 960 calls per row. Process CPU includes workers. Peak threads include the caller.

| Configuration | Actor | Setup | Elapsed ms | CPU ms | Peak threads |
|---|---|---|---:|---:|---:|
| serial | Mech | reuse | 5706.263 | 5703.263 | 1 |
| serial | Mech | fresh | 5712.346 | 5709.694 | 1 |
| serial | C | reuse | 4152.797 | 4150.812 | 1 |
| serial | C | fresh | 4154.504 | 4152.805 | 1 |
| threaded | Mech | reuse | 3937.581 | 8847.439 | 4 |
| threaded | Mech | fresh | 3941.070 | 8828.730 | 4 |
| threaded | C | reuse | 4155.921 | 4153.739 | 1 |
| threaded | C | fresh | 4157.162 | 4155.660 | 1 |

Apple M1 · macOS-27.2.1-arm64-arm-64bit-Mach-O · rustc 1.96.0-nightly (ec818fda3 2026-03-02) · Apple clang version 17.0.0 (clang-1700.3.19.1)
Target: arm64-apple-darwin27.2.0
Thread model: posix
InstalledDir: /Applications/Xcode.app/Contents/Developer/Toolchains/XcodeDefault.xctoolchain/usr/bin


[Protocol](../SWEEP.md)
* Serial [build](../serial-11b.json), [ledger](../m1-serial-11b/ledger.csv) and [raw batches](../m1-serial-11b/raw.txt)
* Threaded [build](../threaded-11b.json), [ledger](../m1-threaded-11b/ledger.csv) and [raw batches](../m1-threaded-11b/raw.txt)
