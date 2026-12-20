# Runtime development fixture check

Use the [v3 consumer and rules](../../PLAN.md). Measure both lifetimes and levels, all 81 fixtures per level and both alternating-length controls in the original order. Preserve each case's input and output hashes, inflation checks, number of calls, twelve rotating rounds, elapsed time, process CPU and worker count. Both lifetime policies count. Replay each raw transcript in a fresh directory and compare the ledgers byte for byte. Keep all losses and refusals. The result describes fixtures only. A full v3 run with all 12 Silesia files per level is required to qualify a candidate.

For each trial use the checked program objects and header from [e089ed2305](../../history-workers/proof-12/README.md), the same C peer and the unmodified v3 worker. Apply the trial's host template changes to the emitted wrapper and link a clean release runtime with MECH_INLINE_OWNER_RECORDS=12. Run the consumer, budget, capacity and concurrency checks before measuring. Keep the runtime and wrapper hashes alongside the unchanged compiler identity. Commit the freeze and changes before collecting. Run each trial once without concurrent builds.

```sh
python3 -B check.py freeze "$PIN" --compiler "$GZIP_CLI" --worker "$WORKER"
python3 -B check.py collect "$PIN" --compiler "$GZIP_CLI" --worker "$WORKER" --inputs "$STAGE" --output "$NEW"
python3 -B check.py replay "$PIN" --output "$FRESH_COPY_OF_RAW_DIRECTORY"
```
