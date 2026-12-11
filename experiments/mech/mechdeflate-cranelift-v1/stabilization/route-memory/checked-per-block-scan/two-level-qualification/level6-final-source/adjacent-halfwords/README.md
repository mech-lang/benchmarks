# Record adjacent halfword selection and the remaining offset rewrite

[Compiler 9637f8ee09](https://github.com/mech-lang/mech/commit/9637f8ee095f4b485eb69c1b1c0ae8671f11cbbc) accounts for all 691 loop obligations and 71,769 reachable actions. [Build and selection result](summary.json) · [Compiler log](stderr.gz)

The compiler accepted the first adjacent store at site 56138. The second pair at site 56142 kept the exact value and selected a two-byte displacement. The compiler could not reconstruct that position from the remaining address arithmetic. Selection rejected the package. The preceding diagnostic compilation and all 120 passing checked-entry tests are included.
