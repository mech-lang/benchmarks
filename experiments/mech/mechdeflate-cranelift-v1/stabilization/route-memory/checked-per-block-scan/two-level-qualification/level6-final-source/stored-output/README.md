# Exercise the standalone and full-input stored branches

The [release compiler](https://github.com/mech-lang/mech/commit/f71d6e72863a9aca82481b57a32122008093a8dc) covered 499 of 691 loops including 1 inactive, and 69,954 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B check-stored.py CHECKOUT COMPILER NEW_DIRECTORY`. The initial check assumed both shorter paths reached the same final-flag expression. The plan showed separate callers. The four controls here damage the empty header, the normal stream flag, and each short final flag independently. Each invalidates the corresponding stored payload.
