# Check folded owner releases and record allocation capacity selection

[Compiler 167e9cc300](https://github.com/mech-lang/mech/commit/167e9cc300327e88d26a731a43fb6e3bc895c5dc) accounts for all 691 loop obligations and 71,769 reachable actions. [Build and selection result](summary.json) · [Compiler log](stderr.gz)

The standard CLI completed the owner-release checks and reached composition of the selected allocation ledger. It stopped because the capacity verifier could not reconstruct an exact count from a work expression. No package was emitted.

All 122 checked-entry tests and the separate executable owner-retirement test passed. The diagnostic trace on the preceding compiler shows the folded release whose block was later removed. The tests reject a swapped inline load and store, removal without a registered replacement, and manual disappearance of that replacement.
