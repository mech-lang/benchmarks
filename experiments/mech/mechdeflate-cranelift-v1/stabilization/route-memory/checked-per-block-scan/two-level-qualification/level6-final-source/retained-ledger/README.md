# Verify reachable effect equality and record the v9 work limit

[Compiler 4f096cb942](https://github.com/mech-lang/mech/commit/4f096cb942d76a8a17e7b224ac858e77b3c0cec6) accounts for all 691 loop obligations and 71,769 reachable actions. [Build and selection result](summary.json) · [Compiler log](stderr.gz)

All 126 checked-entry tests passed, including the phase alternative regression. The standard compiler completed selected loop, owner and effect validation and refused v9 work encoding. No package was emitted. The separate file replay records 129 unlinked functions with memory markers. Its selected expression graph has 10,640 reachable nodes out of 11,140 before compaction. The runtime contract permits 2,048.
