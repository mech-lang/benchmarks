# Measure the two-owner result with single-use work accounting

Use [29](BUILD-29.md) with only its backing changed. Replace the terminal.rs hunk with [24g](BUILD-24f.md). Compare the two complete patches [29](check29/changes.patch) and [29b](check29b/changes.patch) relative to f8ee48d4e1. The latter uses one flag instead of a standard Arc and a flag. There can be one live context and one exclusive result. Only the context can create a second handle, and the last handle is responsible for returning the charged memory. Require all release, transfer, replacement and concurrency checks specified in the two plans. A successful stress run cannot establish the safety of this ownership implementation.

The earlier 24g measured about twice its typical latency on 40 of 272 short reused cases. Test whether the same split recurs when the global identity update is absent. Keep both orders and all lengths regardless of their fixture verdicts.

After the [worker freeze](check29b/pin.json) and all builds and tests, run the same M1 fixture and short panels as 29 once each, with the same inputs, callers, timings, objects, dependencies and checks. Require v3 and paired agreement for every claimed pass. Save all output, including order effects and regressions for both peers. Rerun the analysis in a temporary directory using the commands below. The references include the full default and tuned 17 and 28 runs, plus the two earlier ownership trials and 26. Use the 29b versus 29 results to evaluate the ownership change, and compare to the original 24g to examine the length split.

```sh
python3 -B compare_leaf.py 29 check24f
python3 -B compare_leaf.py 29b check29
```

This development run has no new Silesia measurements. Only integrated builds from a new release compiler can proceed to qualification.
