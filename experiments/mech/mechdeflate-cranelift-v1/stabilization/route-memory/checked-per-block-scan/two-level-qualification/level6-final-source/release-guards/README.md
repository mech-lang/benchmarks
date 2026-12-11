# Verify nested non-null guards and record the eliminated release case

[Compiler 8482428e2a](https://github.com/mech-lang/mech/commit/8482428e2a156e7c9dffc23ba37d46fa8e8df7d3) accounts for all 691 loop obligations and 71,769 reachable actions. [Build and selection result](summary.json) · [Compiler log](stderr.gz)

The diagnostic replay on the preceding build stopped at retirement 22642, site 25669. The current build passed it and stopped at retirement 50677, site 56037. The optimizer replaced the inline reference-count accesses with a shared release before CFG cleanup proved the call unreachable. The compiler still required independent unreachable-block proofs for the original two instructions. All 121 checked-entry tests passed. The Level 6 build emitted no package.
