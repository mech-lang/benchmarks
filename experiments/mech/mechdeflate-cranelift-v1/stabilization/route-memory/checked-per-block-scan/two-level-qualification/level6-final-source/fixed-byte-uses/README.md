# Verify fixed byte store uses and record the indexed replacement boundary

[Compiler 26d72d1449](https://github.com/mech-lang/mech/commit/26d72d14497da879c82e9d198d28d785af1af6cb) accounts for all 691 loop obligations and 71,769 reachable actions. [Build and selection result](summary.json) · [Compiler log](stderr.gz)

The diagnostic probe on the preceding compiler captures the eight-byte write at site 7421. Selection recomputed the word using equivalent shift and OR operations. The new compiler validates the original store operands through those rewrites. All 119 checked-entry tests passed, including mutation of each individual operand.

The standard Level 6 compile advanced to the indexed replacement at site 56138. The private path uses an adjacent halfword address with a two-byte displacement. The compiler rejected that store and emitted no package.
