# Capture bounded grid sampling and the outstanding returned origin

The [release compiler](https://github.com/mech-lang/mech/commit/c2a73928fe2f9b9d9a51a09c41db920bbb8663a9) covered 480 of 691 loops including 1 inactive, and 69,564 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B check-grid.py CHECKOUT COMPILER NEW_DIRECTORY`. Reducing the width in the grid calculation removes three certified samples, and a different multiplier removes the two bisection samples. The inclusive-cut variant has the same coverage as its baseline. The baseline still lacks the returned start needed to test that cut, so this observation is inconclusive.
