# Record stored and coded block joins for the current Level 6 encoder

The [release compiler](https://github.com/mech-lang/mech/commit/60f1d4eac815c0fcdd29cda80fa0122b0b5da1cf) covered 601 of 691 loops including 5 inactive, and 70,554 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B check-relative.py CHECKOUT COMPILER NEW_DIRECTORY`. Both repeat paths cover their stored chunks, relative tokens and literal gaps. Overshooting the length column or discarding the current bit writer invalidates both joins. Returning the old repeated-block prefix invalidates that traversal alone.
