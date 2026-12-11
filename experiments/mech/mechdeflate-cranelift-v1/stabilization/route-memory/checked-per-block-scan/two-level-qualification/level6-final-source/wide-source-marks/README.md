# Record wide access IDs and the first complete machine-code pass

[Compiler 3a5f9f35fd](https://github.com/mech-lang/mech/commit/3a5f9f35fdc7ad8be8234f6182961607ef786f02) accounts for all 691 loop obligations and 71,769 reachable actions. [Build and selection result](summary.json) · [Compiler log](stderr.gz)

The boundary test passed across sites 65,535 and 65,536, with distinct lane and role IDs through 131,071. The standard CLI passed the earlier range check and reached machine-code completion. Selected verification then rejected duplicate read identities. Three short CPU samples from this run show repeated control-flow graph construction during read, store and effect validation. The test harness uses the release build dependency catalog.
