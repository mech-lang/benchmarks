# Checked scan block bounds

The Level 12 work contract from `0fc7e42d` allowed one block per input byte. Repeated prefix-copy charges overflowed unsigned 64-bit arithmetic on nine Silesia input lengths. Compiler `8423c35f` proves a minimum nonterminal block size from the checkpoint, cache and input endpoint guards. The frozen encoder yields a 5,000-byte minimum. A terminal block can be shorter.

All 81 fixture and 12 corpus lengths now fit, including the original initialized prefixes. The [work comparison](level12-work-lengths.json) records mathematical totals from the archived v9 expressions using wide arithmetic, the first overflowing operation if present, and fixed work counted once. For the 51,220,480-byte Mozilla input, the old total was 1,017,256,327,794,563,798,287. The new total is 664,601,909,118,553,139. These are admission bounds. Runtime measurements use the relocated combined archive.

The [two guard substitutions](guards/results.json) check the local source proof in isolation. Lowering the verified distance to 2,500 reduced the bound to 2,500. Comparing the wrong distance removed the stronger bound and restored the per-byte fallback. Both edited test programs subsequently failed the frozen register-frequency profile check. The local assertions read the actual source certificate recorded before that rejection.

Both unmodified encoders emitted identical object bytes, full admission inventories and selected resource records from source and independently decoded bytecode. The [probe](../selected-frozen-forms-v9/frontier.rs) round-tripped both bytecode files exactly. The Level 6 object also matches the preceding release. The [focused logs](tests/) cover 186 passing tests, including the terminal-block boundary and fallback cases.
