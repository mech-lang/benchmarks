# Level 12 ordered minimum trials

The [instruction sample](../medium-samples/README.md) assigned 4,041 and 4,120 of 12,000 observations to the same Level 12 ordered reduction on the two 1,024-byte text cases. Inspecting the linked loop showed that even scalar visits assemble the selected item, and that one input row walks in reverse. Measure two existing general compiler options for this family of reductions. Preserve all proofs and the exact checked outputs. No new optimizer rule or program change.

All patches apply to the Level 12 compiler.mcfg in db92ba8825. Reusing its register profile after changing the instructions led to three [explicit compile refusals](declines20/). The pair trial had 294 lowered blocks versus 289 weights. The other two trials differed in lowered instructions. Drop the affected phase's layout and register profile together across all three measured configurations. Keep the other phase's profiles. The old root-tail extent is already ignored by the compiler in the original build and in all trials. The [pair trial without these two profiles](declines20/unprofiled-pair.txt) still failed production-work validation. The validator reported two activations of source scope 34 in one path. Do not time that configuration.

Run the following builds once each in this order.

1. [check20-original](check20-original/config.patch) is the control with the two affected profile entries removed.
2. [check20-winner](check20-winner/config.patch) also defers packing the winning item until the reduction exits.
3. [check20-end](check20-end/config.patch) instead bases the initial reverse load on the reverse end.

The standalone unmodified Level 12 object reproduced [candidate 17](check17/manifest.json) byte for byte. Run the same Cranelift compiler on mechdeflate.mec with each configuration and the same native limits. At checked object emission stop the library build before packaging. Keep the generated binding identical to the standalone control. Link only each new program.o with the original Level 6 entry, combined wrapper, header, checked runtime and allocator using [the independent link](../../history-workers/link_host.py). Require identical input hashes for every other link component, run the public, capacity, concurrency and lease checks and commit all hashes before starting the timer.

Use [the fixture protocol](PLAN.md) on M1. Measure all 81 fixtures under both lifetimes at both levels plus the separate alternating controls, with all peer and CPU times. Replay each raw transcript in a fresh directory. Compare every row against default and tuned 17 using `python3 -B compare17.py results20 check20-original check20-winner check20-end`. Report the two text cases separately and compare each option with the control. A positive change on a Level 6 row cannot be evidence for a Level 12 compiler option. These results do not qualify the Silesia panel.
