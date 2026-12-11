# Record sliding match and deferral checks

The [release compiler](https://github.com/mech-lang/mech/commit/a4da87437f507a8b45b0317f35becfe9067c5c46) covered 685 of 691 loops including 5 inactive, and 71,576 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B check-slide.py CHECKOUT COMPILER NEW_DIRECTORY`. Both full and clipped phases pass, including all five match queries. The ten independent source mutations reject the targeted local facts. Six scopes and 193 actions still need proof for this build.
