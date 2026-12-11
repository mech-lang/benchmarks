# Private scratch allocation on Apple M1

This diagnostic compares the [original runtime](https://github.com/mech-lang/mech/commit/a710787a186a6d3240d264bb1f13ee4378bb7dca) with [reserved zero pages for private numeric scratch](https://github.com/mech-lang/mech/commit/0bbfe61731f6b2224b3c549d5c2881c8c954204b). Both links use the same two checked Cranelift program objects from the [previous release](../checked-window-products/README.md). The [identities](bindings.json) include both host libraries, drivers and reference objects. These links isolate runtime behavior. The combined production archive requires a separate build with the standard CLI.

Each fixture had a correctness call followed by one timed call for each implementation. The first implementation alternated by fixture. Both calls are retained, including losses. Each ratio divides Mech time by libdeflate time. A smaller value is faster. The first Level 12 diagnostic was particularly affected by scheduling, with 661 ms elapsed versus 439 ms of thread CPU for Mech. These samples cannot establish a stable speedup.

| Level | Runtime | Wins | Mech ms | libdeflate ms | Elapsed ratio | Thread CPU ratio |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 6 | [before](before-6-primed.json) | 69/81 | 29.874 | 51.206 | 0.5834× | 0.5872× |
| 6 | [page](page-6-primed.json) | 70/81 | 30.080 | 49.824 | 0.6037× | 0.6039× |
| 12 | [before](before-12-primed.json) | 52/81 | 660.972 | 875.505 | 0.7550× | 0.7356× |
| 12 | [page](page-12-primed.json) | 61/81 | 387.674 | 535.450 | 0.7240× | 0.7216× |

All 162 Mech outputs in each variant match the frozen expectations and independently inflate. The reference outputs also inflate and have matching hashes across variants. The [before](consumer-before.out) and [after](consumer-page.out) C11 results agree at both work and backing boundaries. The [focused run](tests) passed 205 checks.

The separate allocation trace covers 16 fixtures. For Level 12 on prefix-random-4096 the [original allocator trace](trace-before-12.txt) shows a 4,210,688-byte zeroing request. The [page trace](trace-page-12.txt) no longer has that call. The capacity is reserved in full and the OS supplies zeroed pages on access. A smaller sum of allocator requests does not imply a smaller backing reservation. Columns are name, elapsed ns, allocator ns, zeroed bytes requested through the instrumented allocator, largest request, call count, output length and individual large requests as bytes/alignment/ns. The timed drivers contain no trace instrumentation.

Run [page-replay.sh](page-replay.sh) with absolute paths to the unpacked prior package, the standard Level 6 answer directory's parent, the restored public reference directory with local fixture paths, the two pinned compiler checkouts in order and a new results directory. Use the enclosing release's pinned toolchain and dependencies on Apple arm64. The local fixture manifest embeds absolute paths, so its file hash is machine specific.
