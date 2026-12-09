# Rebuild the qualification harnesses

Use a clean Mech checkout on M1 with the pinned nightly and Cargo's offline
dependency cache. The recipe runs the standard full-catalog build and uses
its Cargo artifact receipts to locate the compiler's libraries. It hard-links
the standard `libmech_gpu.rlib` or copies the same bytes across volumes.

    python3 -B run-regressions.py /path/to/mech /path/to/new-results

Pass `--artifacts` with the JSON output of a standard build to reuse that
exact library. Use `--suite focused`, `--suite unit`, `--suite linked`, or
`--suite packaging` to run one group. Use `--link-target` to reuse an
offline Cargo target for the linked C regressions.

The linked suite exports the source and decoded forms in `v8-forms`. Use
`record-v8.py` from the sealed v8 experiment to compare the twelve digests.
The recipe records compiler identity, commands, statuses, logs and
executable hashes in the new results directory.
