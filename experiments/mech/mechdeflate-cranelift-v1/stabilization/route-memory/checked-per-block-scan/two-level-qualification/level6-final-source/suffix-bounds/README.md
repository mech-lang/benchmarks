# Verify terminal suffix comparisons and carried cursor bounds

The [release compiler](https://github.com/mech-lang/mech/commit/5ba5db724ae68aee9a0edd904a9ecb6aae5e5b45) covered 485 of 691 loops including 1 inactive, and 69,582 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B check-suffix.py CHECKOUT COMPILER NEW_DIRECTORY`. The byte comparator must start at the current word cursor. Restarting it discards the paired budget. Giving the period calculation a nonzero fallback removes the eight reads that relied on the earlier length decision. The parent and inner comparisons each have a bound of 64 advancing visits.
