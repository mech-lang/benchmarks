# Full equal-setup run after the widening proof

Use [equal setup v3](../../PLAN.md) once each for [tuned](../../native16.json) then [schema-only](../../nativedefault16.json) settings on the same M1. Build both at [5efed31094](https://github.com/mech-lang/mech/commit/5efed31094) with the same independently linked runtime. Reuse the identical tuned executable measured in [the separate development check](../../call-profiles/fixture-check/check16/pin.json). Verify its identity again here. Keep the full runs separate from the earlier diagnostic and fixture results. No concurrent compilation, profiling, page accounting or other benchmark.

Run all 81 fixtures and all 12 Silesia files at Level 6 and Level 12 with four rotating roles. Count both lifetime policies and report all 372 paired outcomes. Keep all four changing-length controls separate. Include the per-input CPU and thread counts, total CPU and elapsed time, all losses, regressions and changes relative to both the original baseline and the preceding [candidate 12](../comparison-12/README.md). Retain and independently replay both raw transcripts, comparing ledgers and reports byte for byte.

The targeted Level 6 cases are 128-biased-dynamic and prefix-periodic-1024. Also check all previous full-file wins, heldout-window-32767, natural and Reymont prefixes, and the nine very short stored fixtures. The reduction option is on at both levels of the tuned build. Only Level 6 uses multiple history threads. The default build uses the same explicit compiler resource limits. These M1 runs cannot establish M3 or blind results.

Reproduce the comparison after collecting both transcripts. Run the following in the parent directory.

```sh
python3 -B compare_configs.py ../results/m1-baseline ../results/m1-native12 ../results/m1-native16 ../results/m1-nativedefault16 comparison-16 proof-16
```

Use [compressed_cli.py](../compressed_cli.py) for the freeze and collection steps. It verifies the uncompressed compiler hash using the losslessly stored binary. The v3 worker, source hashes, rounds and scorer are unchanged. After generating the comparison, run `python3 -B proof-16/summarize.py comparison-16` to list the remaining losses and all changes in verdict.
