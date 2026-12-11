# Record zero-count branch verification and the next fixed-width store

[Compiler cb51649577](https://github.com/mech-lang/mech/commit/cb5164957773c701d423d6667562c440e485afe7) accounts for all 691 loop obligations and 71,769 reachable actions. [Build and selection result](summary.json) · [Compiler log](stderr.gz)

The diagnostic compiler probe on the preceding implementation captured three scalar appends with remaining lanes 2, 4, 5 and 6. At site 6865 the optimized count is zero. Constant-false branches still have successors in the selected graph. The validator now follows the exact branch outcomes for that count and verifies both the written prefix and each retained alternative. The six synthetic cases include missing and excess bytes. All 118 checked-entry tests passed.

The [diagnostic files](diagnostic/) use the existing route dump with the preceding build catalog. The [standard build](summary.json) uses the frozen input and configuration.

The new build passes site 6865 and stops at site 7421, an eight-byte append. No package was emitted.
