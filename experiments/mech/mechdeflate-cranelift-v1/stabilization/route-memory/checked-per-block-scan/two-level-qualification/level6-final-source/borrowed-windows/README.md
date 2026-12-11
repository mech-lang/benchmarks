# Check guarded prefix and suffix window admission

The [release compiler](https://github.com/mech-lang/mech/commit/bd339b33b503f4a822be96406c09013a075213d5) covered 475 of 691 loops including 1 inactive, and 69,458 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B ../check-writer.py CHECKOUT COMPILER NEW_DIRECTORY windows`. A 511-byte entry condition loses all three 512-byte samples on that branch. Inverting the parent removes the two sparse windows. Widening the offset limit by one byte beyond the available word removes exactly the last byte proof.
