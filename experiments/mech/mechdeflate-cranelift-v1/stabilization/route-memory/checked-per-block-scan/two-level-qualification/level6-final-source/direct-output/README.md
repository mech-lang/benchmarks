# Record the single-block adaptive writer and literal gap checks

The [release compiler](https://github.com/mech-lang/mech/commit/a846d794b69caca7cca820ef4910429d5ac3779a) covered 610 of 691 loops including 5 inactive, and 70,828 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B check-direct-output.py CHECKOUT COMPILER NEW_DIRECTORY`. A stale count invalidates the histogram and its literal loop. A stale writer row or final byte destination loses both compressed write paths and the final append. The two code table reads per recipe and the literal codebook loads still need their own bounds.
