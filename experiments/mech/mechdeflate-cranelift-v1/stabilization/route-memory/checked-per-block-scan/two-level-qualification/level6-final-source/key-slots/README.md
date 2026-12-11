# Verify canonical code slots and packed header progress

The [release compiler](https://github.com/mech-lang/mech/commit/5efc44d62b7a8354079567be59ee6b49c361fa32) covered 587 of 691 loops including 5 inactive, and 70,377 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B check-keys.py CHECKOUT COMPILER NEW_DIRECTORY`. Six assignments and two direct header walks are present. Moving the counter and clobbering the width independently remove all six assignments and both header walks. The stalled shared search stops earlier, so its reader checks the exact refusal at all seven previously certified phase headers. The first reader expected the later writer inventory. The corrected check uses the same recorded compiler outputs.
