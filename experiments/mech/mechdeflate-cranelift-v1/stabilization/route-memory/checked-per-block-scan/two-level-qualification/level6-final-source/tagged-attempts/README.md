# Record fifteen tagged search scopes and a clipped variable-stride traversal

The [release compiler](https://github.com/mech-lang/mech/commit/65695101d4212ccefd39af396175b0a548bf74b8) covered 647 of 691 loops including 5 inactive, and 71,041 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B check-tagged.py CHECKOUT COMPILER NEW_DIRECTORY`. The five parent searches each retain a two-transition suffix and one-transition prefix. Breaking either decrement, retrying too early, or substituting a distance for the count invalidates all five families. Stalling the adaptive cursor loses the traversal and 23 reads. Removing one byte from the grouped guard loses its eighth byte.
