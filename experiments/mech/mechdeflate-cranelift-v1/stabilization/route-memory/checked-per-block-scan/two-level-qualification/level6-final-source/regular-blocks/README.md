# Check clipped regular match blocks and token ranges

The [release compiler](https://github.com/mech-lang/mech/commit/f858fd197de32fc6fdfaf2473b94efbbdc26bf2e) covered 591 of 691 loops including 5 inactive, and 70,405 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B check-regular.py CHECKOUT COMPILER NEW_DIRECTORY`. The repeated and periodic arms advance by at least 300,000 bytes on each nonterminal block. Both allow at most 304,999 bytes in a block and 1,183 match tokens. The controls exercise overlap, an oversized match, insufficient rounding reserve and an extra terminal element. Each removes the affected token range and append proofs.
