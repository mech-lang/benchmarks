# Record captured histogram and singleton key bounds

The [release compiler](https://github.com/mech-lang/mech/commit/91501c12acec415f0c3756bbef7fe7aa95dab7d0) covered 605 of 691 loops including 5 inactive, and 70,783 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B check-enclosing.py CHECKOUT COMPILER NEW_DIRECTORY`. The short alphabet selectors are bounded at 288, 320 and 19. Widening the key mask loses all three price selectors and preserves the alternate bounds. Changing one histogram arm to an appended row loses both current-row checks inside its consumer.
