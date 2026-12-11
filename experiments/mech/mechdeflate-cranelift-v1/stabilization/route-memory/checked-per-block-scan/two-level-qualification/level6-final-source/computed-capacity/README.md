# Verify computed capacities and capture the terminal read scope mismatch

[Compiler 118b84bed8](https://github.com/mech-lang/mech/commit/118b84bed8b7c9004c12f88026301ec0eddf3e09) accounts for all 691 loop obligations and 71,769 reachable actions. [Build and selection result](summary.json) · [Compiler log](stderr.gz)

Both dynamic capacity requests now carry their exact source operand through selection. The divide-by-three request at 41961 is selected as a multiply-high and a shift. The constant request remains independently checked. All 123 checked-entry tests passed.

The allocation checks passed. The selected work walk rejected the eight-byte read at source site 68555. Its final operation executes in the enclosing loop 636 on the exit from 644. The identical CLI trace records both scopes. The failed build emitted no package.
