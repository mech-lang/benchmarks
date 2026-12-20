# Locate remaining work on text inputs after the two reduction changes

Use the archive from [the full M1 run](../../native17.json) and the same signal sampler and pinned C objects as [the earlier profile](../medium-samples/). Collect 12,000 main-thread program counters per case. Verify both output hashes on each invocation of the sampling harness. Save all seven raw files and all symbol counts. Compare the two names for the same 1 KiB prefix at both levels. Use the 1 KiB periodic control and the 4 and 8 KiB natural prefixes to distinguish common paths from match search. Inspect hot loops by address in the pinned executable before choosing a compiler change. Instruction sampling is diagnostic only, with interruption and scheduling bias. Record no speed results from this executable.

Use Python 3 with bytecode generation disabled. Run `sample.py link NEW_BINARY PACKAGE BATCH_V2` to generate the pin, then `sample.py collect NEW_BINARY LEVEL6_FIXTURES m1`.
