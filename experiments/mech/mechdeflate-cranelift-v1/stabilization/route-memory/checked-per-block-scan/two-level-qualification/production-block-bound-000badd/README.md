# M1 per-block Level 12 proof

Compiler commit `000badd1a9fce535984ca9b888c8277736679908` certifies the literal-frequency traversal over the exact collected block. Its zero-seeded rank advances by one. The source proof connects both endpoints to the scanner and its carried beginning, including the rewind path. The composition charges at most twice the full input length for the visits across the call, including terminal visits.

The [standard CLI capture](result.json) covers 38 of 81 invocation bounds and 472 of 606 effects in frozen Level 12. The next scope is the selection-pass traversal at header 2926. Both [source and decoded proof replays](source-and-decoded.json) agree. Substituting the scan position for the block end or changing the rank stride removes this local certificate.

The pinned scan still refuses the saved AArch64 layout. The reduced literal replay still refuses the physical backedge under the published reduced-entry configuration. The standalone stored replay remains at its prefix coverage gap. All six [build statuses](capture) are recorded. The combined build returned exit 1, so production C11, the two public smokes, and both timing campaigns remain pending.

The [layout isolation](diagnostic) uses a scratch copy of the scan configuration with only the first phase-layout entry removed. It reaches the separate terminal-span selection obligation. The pinned run uses the original configuration and retains the original layout failure.

```sh
python3 -B replay-block-span.py "$MECH_CHECKOUT" "$STANDARD_ARTIFACTS" \
    "$MECH_CHECKOUT/libraries/mechdeflate/mechdeflate.mec" "$RUN/collected-block-proof"
```

See the [preceding M1 checkpoint](../production-admission-6f83671) for the reduced C11 commands, the 102 retained and new test results, and the 12 sealed v8 digests.
