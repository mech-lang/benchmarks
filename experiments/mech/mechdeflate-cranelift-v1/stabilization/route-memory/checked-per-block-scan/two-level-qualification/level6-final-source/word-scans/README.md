# Verify whole-call word and scalar scan budgets

The [release compiler](https://github.com/mech-lang/mech/commit/08361c5a9937dc01fcd082c5099e8ae383a094fd) covered 389 of 691 loops including 1 inactive, and 69,122 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B ../guarded-strides/check-progress.py CHECKOUT COMPILER NEW_DIRECTORY --words`. The root is bounded by floor(N/8) advancing visits plus its final check. The remainder is bounded by seven advances plus one check over the whole call. Each of the three additional mutations removes the pair of budgets and nine read proofs.
