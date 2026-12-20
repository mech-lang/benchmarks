# Private heap census for numeric range builders

Start from the [frozen tuned objects](../fixture-check/check16/manifest.json). Copy the GPU crate and apply [trace.py](trace.py) only to the copy. Compile with the same 12 inline owner records. Keep the host template, allocator, checked objects and header unchanged. The [runtime command](compile.log) and [host command](host.log) identify the only tracing components. Link a copy of the matched consumer in emit mode with [records.py](records.py). Use its arguments in this order, all as paths.

1. The equal-setup-v3 directory and v3 input stage.
2. The pinned batch-v2 peer directory and checked object directory.
3. The tracing runtime directory, allocator object and corresponding fixture-check manifest.
4. An unused output directory.

Run one Mech call per level and fixture in its own process without a timer. Verify the prefix, inflate and compare the stream size and digest with the original ledger. The program emits one line per heap allocation with the slot, element count, stride, bytes, alignment, zero initialization and page mapping flags. A free line names a private retirement. Direct output transfers leave the heap without a free line. Fixed-transform storage and visits are separate. This census omits allocations outside the compact heap. Its requested byte totals include all generations of a growing row. They do not measure peak memory, system page faults or elapsed time.

Retain all 162 cases before and after a change and use [compare.py](compare.py) to compare the two directories. Production timings must use uninstrumented builds and the separate [fixture plan](../fixture-check/PLAN.md).
