# Serial and threaded Level 6 comparison

Use the [equal setup v3 consumer](../paired.c) with the same four rotated roles. The panel comprises all 120 Level 6 size cases in the original qualification 04 known/matched/plan.json, in published order. Read the original mid-file offsets. Check every source and prefix hash against the plan and the [branch evidence](routes.csv), then verify byte identity of both compressed streams, prefix, capacity, and inflation before and after each case.

Run eight rounds per case, one call per role per round. Use the median elapsed ns per call separately for both reused and both fresh setups. Count every reused Mech median at or below its paired libdeflate median. The size target is 120/120 with reuse on the threaded build. Keep the fresh and serial series as separate controls. Require zero thread starts for both libdeflate roles and for serial Mech. Publish all timing batches including process CPU and observed starts.

Use the same compiler commit, build flags, original Mech sources, limits and pinned C objects for both. Generate the serial configuration by deleting the striped index opt-in and adding an explicit zero history worker count. Confirm that both provider imports are absent from the serial object. No timing on a partially verified package. Commit plans and hashes before collection and retain any failures in a fresh directory. Run the two measurements consecutively on the same host.

For each label run the following commands with the original suite path, corpus directory, compiler binary and independently linked worker directory. Commit both freezes before either collect command.

```sh
python3 -B sweep.py freeze "$LABEL" "$PIN" --suite "$SUITE" --worker "$WORKER" --compiler "$CLI"
python3 -B sweep.py collect "$LABEL" "$PIN" --suite "$SUITE" --worker "$WORKER" --compiler "$CLI" --corpus "$CORPUS" --output "$NEW"
```
