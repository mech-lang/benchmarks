# Equal setup on the new worker and short-call builds

Use the unchanged [v3 plan](../../PLAN.md) on this M1, first with the [tuned build](../../native12.json) and then with [the same compiler and schema-only settings](../../nativedefault12.json). Run each frozen build once in a new directory with no builds, profiling or page instrumentation running. Store both raw transcripts under results/m1-native12 and results/m1-nativedefault12. Reprocess each in an independent replay directory. Compare the reproduced reports and ledgers byte for byte.

Both policies count. Report every one of the 372 paired comparisons and retain the four separate changing-length controls. Every fixture gets twelve rounds, every full file four rounds. Include worker starts, elapsed time and CPU including worker threads. The C peer, global limits, input order, output digests and Mech sources are unchanged. Check inflation and exact pinned streams before and after every case.

The two measured variants use the same independent runtime link procedure. The tuned build allows up to three history workers in addition to the caller and opts into within-call feedback in the Level 6 configuration. The [separate census](../feedback-12/PLAN.md) compares this setting on and off. Its instrumentation and builds never enter timed runs. Default settings leave the predictor adjustment disabled. Both measured variants contain the generic runtime changes for terminal calls.

Compare with the original v3 baseline and the last complete run from candidate 10, including every regression. These comparisons include compiler changes and scheduling variation. They cannot isolate a single optimization. Generate the joined report from this directory's parent with the following command.

```sh
python3 -B compare_configs.py ../results/m1-baseline ../results/m1-native10 ../results/m1-native12 ../results/m1-nativedefault12 comparison-12 proof-12
```
