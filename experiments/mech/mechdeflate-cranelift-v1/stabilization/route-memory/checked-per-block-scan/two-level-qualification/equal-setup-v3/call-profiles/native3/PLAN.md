# Native work evaluator and context registry

Use the unchanged [equal setup v3 plan](../../PLAN.md), consumer, reference streams, fixture order and joint verdict. Compare all policies at both levels with [the unchanged tuned baseline](../../baseline.json) on the same M1. Report fresh and reused elapsed time, total process CPU and observed worker starts, including losses. Keep alternating lengths separate. The additional development targets are a reused median below 50 ns for lengths through eight bytes at Level 6 and seven bytes at Level 12, and an alternating to fixed ratio no greater than 1.10. Score the 128 to 1,024 byte inputs separately as well.

Candidate mech-lang/mech commit 9bea93bc1c720de7f17ce897b1b13276e0bcb7e7 includes the source-derived bounds, two-entry build, native work evaluator and context registry reuse. No changes to Mech inputs, tunings or native compile limits. [Input digests](inputs.sha256) include the assembled source and both checked objects. Build the CLI with nightly-2026-03-03 rustc and the pinned release dependency cache. Local crates use size optimization, 12 codegen units, disabled debug assertions and no embedded bitcode. The runtime uses the package builder's locked offline release Cargo invocation. A scratch target directory is discarded after retaining the generated static library. The earlier CLI binary differs, so attribute changes to the whole candidate.

With the [schema-only default](default.mcfg) applied to both entries the first entry fails selected word pack verification before the library can be linked. The compiler cannot prove that the current initialized length admits the subtraction. Keep the [diagnostic](default-rejection.log.gz) and record that cell as unavailable. Neither a default timing nor a speed comparison to that configuration can be inferred.

Require the checked package, C failure and lifetime tests, independent concurrent contexts, eight simultaneous threads on one shared context, and all pinned output checks. The [focused test log](rust-tests.txt) covers the compact program and runtime modules in the cached test harness. No M3 result or independent blind review is implied.

After freezing the [worker and build](../../native3.json) in git, collect once in a new directory and join the raw ledgers.

```sh
python3 -B qualify.py collect native3.json --worker "$WORKER" --compiler "$CLI" --inputs "$STAGE" --output results/m1-native3
python3 -B call-profiles/compare_candidates.py results/m1-native3 results/before-after-3
```
