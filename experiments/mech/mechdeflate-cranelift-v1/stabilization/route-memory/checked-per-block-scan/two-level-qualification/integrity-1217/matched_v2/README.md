# Equal setup qualification v2

Read primary.csv first. Each of the 81 fixtures and 12 full Silesia files must
beat libdeflate at both levels under both reuse and fresh setup (372 comparisons).
A tie or loss fails the development screen. verdict.txt records this decision.
A successful replay means the data parsed, even when the screen failed.
Inspect cases.csv for losses, order splits, uncertainty and A versus B.
The earlier matched and release protocols retain their separate identities.

Use independent new directories and freezes per machine and per default or
tuned configuration. Commit the plan, build receipts, freeze and plan digest
in the benchmarks repository before collecting. Retain raw data and failures.
Run on M1 and M3 and repeat with an independent reviewer's unseen files
before claiming a win. The screen alone cannot establish one.

Elapsed and process CPU totals cover the same batches. CPU includes worker
threads and the surrounding wall-clock reads. A zero CPU delta is retained.
Thread counts are maximum post-batch process snapshots, including idle
threads. Short-lived threads can exit before observation. They are not a
measure of active parallelism. Cold rows are recorded separately.

For every 1–8 byte input the worker also times 256 calls at each of lengths
n and n-1, grouped versus alternating every call, using the same prefix
and single-call wrapper. Both orders and both policies are retained.
Inspect mech_change_ratio against 1.10 on reuse. These diagnostic blocks
do not contribute to primary times. The original pinned body checks still
apply, including exact Level 6 identity for this baseline experiment.

# Matched context comparison and reviewer draw

 Work from this directory on Python 3.14. Use absolute paths and new output directories. No run is eligible just because its files agree with one another.

## Reviewer instructions

Wait for the implementing team to commit the evaluation plan and deliver a completed freeze plus its SHA-256 through a separate channel. Obtain this directory and its sibling `records` from the agreed benchmarks commit. Check that the two commits, archive, CLI, worker identities and command plan in the freeze match the agreed candidate. Keep the files for this draw private until then.

Choose at least one previously unused full file, each 1,050,000 to 67,108,864 bytes, in an otherwise empty directory. Pick files you can share for replay. Every file must be a distinct regular file. Preserve names and bytes when transferring the directory. The output file must be outside that directory.

```sh
python3 -B holdout.py "$FREEZE" "$FREEZE_SHA" "$FILES" "$MANIFEST"
```

Send the manifest and unchanged file directory, and convey the printed manifest digest independently. Keep a copy. The generator refuses to overwrite a manifest. It verifies the frozen protocol, draws new random seeds and commits the identities of the ordered inputs and prefixes before evaluation. A digest protects against substitution only if the recipient knows the right digest. Reviewer custody, sign-off and keeping challenges out of development remain human responsibilities.

The controlled experiment has 16 independent draws, each with two lengths, two alphabet widths and two directions. The two policies make 16 conditions. Report the second and fifteenth ordered ratios separately for each condition. The generator also makes 415 stream checks per level, 64 exploratory items and ten additional items per full file. Draws, cases sharing bytes, policies and traversal directions must not be pooled as independent replicates. A subsequent tuning change retires this draw.

## Freeze and verify

A is the reviewed two-level archive. B must be the relocated candidate. R is the independent earlier encoder. Build each consumer using its independently recorded archive digest and the same frozen libdeflate objects. Use the identity digests printed by the builds. Preserve the build receipts, programs, full candidate, link maps, command plan, input inventory and Git trees. Exclude profiling binaries and component relinks.

```sh
python3 -B build.py "$PACKAGE" "$PIN" "$PEER_OBJECTS" "$WORKER"
python3 -B seal.py "$MECH" "$BENCH" "$ARCHIVE" "$PLAN" "$CLI" "$FREEZE" \
  --a "$A" --b "$B" --r "$R" --id-a "$ID_A" --id-b "$ID_B" --id-r "$ID_R"
```

For a reviewer challenge, make an empty destination `$RUN`. Retain the final printed digest of the independent reference stage as `$REF_SHA` before looking at candidate outputs, then retain the printed plan digest as `$PIN`. Store receipts independently of the measured packet.

```bash
args=("$FREEZE" "$FREEZE_SHA" "$MANIFEST" "$MANIFEST_SHA" "$FILES" "$REF" "$RUN")
python3 -B unseen.py reference "${args[@]}" --r "$R"
args+=(--reference-pin "$REF_SHA")
python3 -B unseen.py plan "${args[@]}"
args+=(--pin "$PIN")
for phase in before collect after; do
  python3 -B unseen.py "$phase" "${args[@]}" --a "$A" --b "$B" || exit 1
done
python3 -B unseen.py replay "${args[@]}" --out "$TABLES"
```

For the full development collection, use the brief and regenerated stage. The 619 entries produce 1,238 lifetime rows with overlap. Check both workers before and after, including the separate 830 raw stream comparisons. Retain the plan digest outside the measured directory. The replay checks the externally pinned stream digests on the 619 cases and also decodes all retained generated frames.

```bash
args=("$FREEZE" "$FREEZE_SHA" "$BRIEF" "$STAGE" "$RUN")
python3 -B known.py plan "${args[@]}"
for phase in before collect after; do
  python3 -B known.py "$phase" "${args[@]}" --a "$A" --b "$B" --pin "$PIN" || exit 1
done
python3 -B known.py replay "${args[@]}" --pin "$PIN" --out "$TABLES"
```

Measure on each otherwise idle target with one timing process. Visit A, B, B, A and reverse the case order halfway. Rotate the four roles each round. Both policies include output allocation, prefix copy and release. Fresh includes context creation and destruction for each call. No worker handoff, diagnostic logging or inflate check occurs inside the timed batches. Record isolated first-call time and process peak RSS separately. Include every block with its original order. The bootstrap intervals resample matched blocks within each visit and order and are descriptive. They cannot certify independent sessions or a simultaneous win.

## Test the controls

```sh
python3 -OB test_protocol.py
python3 -OB test_gate.py
python3 -OB test_holdout.py
python3 -OB test_unseen.py "$A" "$R" "$ID_A" "$ID_R"
```

The last test exercises the challenge flow using known seeds and an identical-build control. It is excluded from timing and confirmation. Failures or inconclusive results must remain visible. Never retry an unchanged run to select a winner.
