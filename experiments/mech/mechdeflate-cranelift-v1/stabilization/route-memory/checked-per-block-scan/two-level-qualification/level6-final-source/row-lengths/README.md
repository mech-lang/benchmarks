# Record guarded row-length proofs and three refusal controls

The [release compiler](https://github.com/mech-lang/mech/commit/2b6f8ad1724b0b925ad1b9b041f47cf219ea36e9) covered 496 of 691 loops including 1 inactive, and 69,931 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B check-lengths.py CHECKOUT COMPILER NEW_DIRECTORY`. The baseline gives exact extents to three input-sized rows. Underflow and a shortened initializer each remove the subtraction-based proof. Moving the final read beyond its guaranteed reserve removes the trailing-window proof.
