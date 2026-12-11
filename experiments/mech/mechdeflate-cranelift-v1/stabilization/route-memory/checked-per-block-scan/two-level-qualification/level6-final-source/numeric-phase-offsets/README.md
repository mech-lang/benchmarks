# Validate numeric phase stores and retain the final effect comparison

[Compiler d25754fbad](https://github.com/mech-lang/mech/commit/d25754fbadce83f65ff6206813db2317a936d8d1) accounts for all 691 loop obligations and 71,769 reachable actions. [Build and selection result](summary.json) · [Compiler log](stderr.gz)

The numeric phase passes its address, width, value and displacement checks. All 125 checked-entry tests passed. The compiler completed the call graph walk, checked selected loop coverage and stopped on the final comparison of the source and selected effects. The failed build emitted no package.
