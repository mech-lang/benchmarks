# Record the two direct window proofs and four local failures

The [release compiler](https://github.com/mech-lang/mech/commit/34ec0b816494a5eda17943795453b828a331e2be) covered 605 of 691 loops including 5 inactive, and 70,763 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B check-direct.py CHECKOUT COMPILER NEW_DIRECTORY`. Dropping the latest tokens, swapping length and distance, or changing the reindex step removes both appends and both loop proofs. A mismatched suffix hash width removes only the second window.
