# Verify mapped U16 history rows and sparse sampling guards

The [release compiler](https://github.com/mech-lang/mech/commit/fe2de540470d9d36aeba910a70923d825d33b9cc) covered 491 of 691 loops including 1 inactive, and 69,851 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B check-maps.py CHECKOUT COMPILER NEW_DIRECTORY`. Three maps carry 98,304 initialized elements each and one carries 65,536. Widening the hash from 15 bits to 16 invalidates 30 history effects. Widening the entry guard or shortening the trailing reserve invalidates both sparse scan budgets. Selected reads still require validation during complete library emission.
