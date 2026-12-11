# Record mask progress and bisection controls

The [release compiler](https://github.com/mech-lang/mech/commit/224d5c08021682f8d01e67b54bd67d6ad8d699e7) covered 480 of 691 loops including 1 inactive, and 69,468 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B ../check-writer.py CHECKOUT COMPILER NEW_DIRECTORY groups`. The bit-clearing loop has at most eight groups of 64 advancing visits, plus its terminal test. A stale mask or a stopped cursor removes that proof. Stalling the high endpoint removes all four bisection bounds.
