# Record split literal effects and three failed local proofs

The [release compiler](https://github.com/mech-lang/mech/commit/c3072f3d15471a34c70705859f6872f88bcd51c4) covered 504 of 691 loops including 5 inactive, and 70,026 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B check-split.py CHECKOUT COMPILER NEW_DIRECTORY`. The admitted literal traversal retains its 4,096-byte minimum nonterminal advance and the pre-flush P + 2N + 597B bound. Changing the single-byte predicate, shifting by the wrong width, or using a stale result removes all four token append proofs. The other public arms still need their own checks.
