# Record counted writer and indexed cursor checks

The [release compiler](https://github.com/mech-lang/mech/commit/ddbd223df464b95fcd1cff0d6d8a3ac22618db9a) covered 672 of 691 loops including 5 inactive, and 71,450 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B check-counted.py CHECKOUT COMPILER NEW_DIRECTORY`. The original joined both medium output choices, including literal pairs, with no missing operations in that path. Indexed lookahead accounted for 25 more reads. Twelve mutations independently test grouped skip progress and limits, suffix bounds, wrong token counts and positions, excess literal reads, lost prefixes, and stale headers. The enclosing entry still has 19 uncovered loops.
