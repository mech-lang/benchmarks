# Record fourteen bounded search loops and four counter mutations

The [release compiler](https://github.com/mech-lang/mech/commit/5e9291c14698b52dd75c43c4dce4bf7927cb7bab) covered 631 of 691 loops including 5 inactive, and 70,986 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B check-attempts.py CHECKOUT COMPILER NEW_DIRECTORY`. The retained logs use missing for local latches. The checker and JSON now name that list missing_latches to avoid a collision with the total gap count. The assertions were verified against the retained raw inventories. Stalling the outer search loses both outer ranks. Each nested walk still has a separate eight-bit upper bound in that mutation. Stalling the inner step, shifting the packed field, and dropping a predecessor decrement each lose the required local proofs.
