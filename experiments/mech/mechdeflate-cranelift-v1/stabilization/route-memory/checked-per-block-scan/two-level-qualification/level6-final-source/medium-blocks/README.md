# Record packed matches and whole-call phase budgets

The [release compiler](https://github.com/mech-lang/mech/commit/ba7272b7a9f66f313b0b3e7e394fdb15d50feb11) covered 667 of 691 loops including 5 inactive, and 71,383 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B check-links.py CHECKOUT COMPILER NEW_DIRECTORY`. The standard compiler certified six ordered insertions and the disjoint updates in both search chains. It checked byte and word extensions, the carried token count, all six correlated budgets and both block prefix probes. Thirteen independent mutations target chronology, cutoff, span, count and progress. The remaining gaps are recorded in the original compiler inventory.
