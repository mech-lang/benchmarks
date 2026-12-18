# Why the first qualification stopped

These are pre-measurement failures and diagnostic reruns on the Apple M1. They award no performance points. The December 13 timing rejection remains separate.

* Attempt 01 used benchmarks aa25a21f6 with an incorrect relative path during input preparation. It stopped before compilation. The corrected path is in 358964e12.
* Attempt 02 started in clean checkouts at Mech a118ec47536dfe1f4ccc1216c05460db861888ef and benchmarks 358964e12fb154b75bcf5fa92ab273cdb0eeca4f. Both unit groups passed. The CLI hash begins with 12dbff39. The standard build supplied 354 libraries. The focused regression run stopped qualification with 25 passes and one failure. No performance session started.
* The assertion at checked_block_scan.rs line 307 compared selector 2126 with 2121. These are SSA value IDs. The old test also referred to the previous cache carry loop. We compared the retained kraftfloor2mapped and development Level 12 compiler reports independently of the failing test. The scan and production resource sections match byte for byte after sorting JSON keys and using compact JSON separators. The new locations and the two full report hashes are in scan-evidence.json.
* The two indexed stores at sites 875 and 1263 use selectors 1881 and 2126. The carry loop header is 8378, its latch is 8379 and its certified read and replacement are 8401 and 8416. The proof contains 83 loops and 613 effects. Mech 83ac87b6895ab442aeb1634529c5d3f3d9a7a328 pins those exact values and checks the operand roles, loop ownership and access kinds in both source and decoded forms. The admission engine and compression algorithms did not change in this repair.
* Rehearsal r1 failed to compile due to a missing Rust borrow in the new assertion. The corrected rehearsal r2 passed 231 distinct tests, all 12 object digest checks and the two guard refusal probes. It used the attempt 02 catalog with the revised test on the development checkout. These logs have no standing as qualification receipts. The subsequent campaign starts at preparation with an empty destination, its own fresh builds and both unit invocations.

## Checking the evidence

Use Python 3.14. Obtain the SHA-256 of SHA256SUMS from the review commit independently. Run the following inside this directory.

~~~sh
python3 -B check.py "$PIN"
~~~

The packet keeps the refusal, diagnostic commands, test lists, transcripts and inventories. Absolute paths identify the original machine. The original failed qualification, release target and test executable remain on that machine. Memory sampling began partway through the test build. After both unit invocations finished, unused dependency cache entries were inventoried and removed. After the attempt failed, APFS shared already identical pages in inactive library intermediates. The CLI, catalog, library digests and unit receipts were verified again. Untimed scratch builds for the separate rehearsal are reproducible from source. Their executables, temporary link cache and duplicate source export were retired after hashing. No measured worker or measurement was retired.
