# Full equal-setup run after exact range sizing

Run [equal setup v3](../../PLAN.md) once each for [tuned](../../native17.json) followed by [schema-only](../../nativedefault17.json) on the same Apple M1. Use one compiler and the identical independently linked runtime for both. The tuned worker must have the same identity as the [frozen fixture trial](../../call-profiles/fixture-check/check17/pin.json). Do not run a concurrent build, profiler, allocation counter or other benchmark.

Use the original 81 fixtures and every full Silesia file at Levels 6 and 12. Rotate the four timed roles. Both reuse and fresh setup count for both peers. Keep the four alternating-length controls separate. Check all input, prefix, stream and inflation results and retain the raw transcripts. Compare the 372 mandatory results to the baseline, [the preceding tuned build](../comparison-16/README.md) and the new default run, including all increases, changes of verdict, thread counts, process CPU, and total elapsed times. Replay each transcript separately and compare the ledger and report byte for byte.

The fixture trial changed the reused 128-byte biased verdict. Check that result and the 1,024-byte periodic prefix. Retain every short and natural prefix, including the 262,144-byte slowdown. Report all 48 full-file time changes. This run is local to the M1. An M3 and independent blind run are still needed.

Use [the compressed executable reader](../compressed_cli.py) to freeze and collect both workers. It checks the uncompressed compiler hash. From the equal-setup-v3 directory regenerate the comparisons after collection.

```sh
python3 -B history-workers/compare_configs.py results/m1-baseline results/m1-native16 results/m1-native17 results/m1-nativedefault17 history-workers/comparison-17 history-workers/proof-17
python3 -B history-workers/proof-16/summarize.py history-workers/comparison-17
```
