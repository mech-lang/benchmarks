# Verify all selected scalar writes and record the first ownership mismatch

[Compiler 6dbce4a053](https://github.com/mech-lang/mech/commit/6dbce4a0539a6da5cf2be9cf483e32be3052cb1b) accounts for all 691 loop obligations and 71,769 reachable actions. [Build and selection result](summary.json) · [Compiler log](stderr.gz)

Selection now passes the complete scalar store walk, including both displaced halfword writes. All 120 checked-entry tests passed with the strengthened test for a lost scale instruction. The standard Level 6 build then stopped at a last-use owner release. The failed build emitted no package.
