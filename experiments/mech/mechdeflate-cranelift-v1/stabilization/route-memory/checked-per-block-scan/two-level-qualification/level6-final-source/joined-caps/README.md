# Verify the active and alternative match length bounds

The [release compiler](https://github.com/mech-lang/mech/commit/aa7685b0075827c506d2d7481bdd47a21aaead2c) covered 461 of 691 loops including 1 inactive, and 69,301 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B check-caps.py CHECKOUT COMPILER NEW_DIRECTORY`. Widening the alternative limit from 258 to 514 changed the three local budgets from 32, 258 and 254 to 64, 514 and 510. Removing the limit invalidated all three, losing twelve loop proofs across the module. The compiler now also validates the scalar layout at all 35 enum pack sites.
