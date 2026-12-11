# Record indexed distance and counted output checks

The [release compiler](https://github.com/mech-lang/mech/commit/4933cca1bf706e5d5961c2759b1d6218ea574ef3) covered 678 of 691 loops including 5 inactive, and 71,549 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B check-epoch.py CHECKOUT COMPILER NEW_DIRECTORY`. The original passes the local distance, match, count, block and output checks. Twelve independent mutations each invalidate the relevant local proof. The complete entry still has 13 unresolved scopes and 220 unresolved actions.
