# Level 6 comparison at ed0dc70d65 on Apple M1

Use the frozen [serial](serial-11b.json) and [threaded](threaded-11b.json) builds from the same [compiler](https://github.com/mech-lang/mech/commit/ed0dc70d65). Run the [size sweep](SWEEP.md) in that order with no other builds or profiling running. The threaded build uses the checked-in Level 6 configuration. The serial build uses the same settings with the two worker providers disabled by [serial_config.py](serial_config.py). Each build uses the normal checked object emission and an independent release runtime link with MECH_INLINE_OWNER_RECORDS=12.

The primary count is the threaded build's paired reuse wins out of 120. Also report serial reuse, both fresh results, all differences and any regressions. Keep the earlier qualification 04 B measurements for both lifetimes separate. The earlier runs use a different sampling protocol. Replay the new transcripts from fresh directories and compare the resulting ledgers byte for byte.

After collection and replay, run `python3 -B compare.py 11b "$PRIOR_LEDGER"` from this directory with qualification 04's ledger. The script verifies that ledger against the route study hash and joins exact files, lengths and lifetime policies. Raw results go into m1-serial-11b and m1-threaded-11b. The combined report goes into comparison-11b.
