# Record returned grid intervals and branch-dependent allocation bounds

The [release compiler](https://github.com/mech-lang/mech/commit/42602cd852665630c55d611591f1c2fd7d6cd2f7) covered 617 of 691 loops including 5 inactive, and 70,851 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B check-intervals.py CHECKOUT COMPILER NEW_DIRECTORY`. Marking the bypass record ready or reversing the stored interval removes both allocation bounds, the stored traversals and the suffix count. Swapping the subtraction in the suffix request removes its allocation alone. The prefix handoff to the suffix writer and selected validation are pending.
