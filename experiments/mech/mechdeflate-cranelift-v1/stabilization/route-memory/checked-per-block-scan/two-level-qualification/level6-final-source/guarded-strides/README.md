# Record checked stride and row window proofs

The [release compiler](https://github.com/mech-lang/mech/commit/1971fba95605ded41bd9cc72a58c8d6486203d59) covered 387 of 691 loops including 1 inactive, and 69,109 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B check-progress.py CHECKOUT COMPILER NEW_DIRECTORY`. The shortened entry guard invalidates the eighth byte. Weakening the pre-subtraction check from eight bytes to seven invalidates 448 window reads. A zero stride removes the affected loop budget. The checks inspect the local proof for each change.
