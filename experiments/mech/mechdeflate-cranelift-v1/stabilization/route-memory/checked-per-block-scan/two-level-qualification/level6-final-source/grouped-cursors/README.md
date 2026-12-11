# Record two index scans and six fixed alphabet gathers

The [release compiler](https://github.com/mech-lang/mech/commit/3254377b04542a5276b4cc4abd716d81bb0d8145) covered 513 of 691 loops including 5 inactive, and 70,087 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B check-cursors.py CHECKOUT COMPILER NEW_DIRECTORY`. The first version failed to compose the group budget because multiplication requires two expressions. The corrected build covers 24 input reads and five link writes. A link overshoot drops one selector. The other five changes exercise lookahead, epoch alignment, and three independent premises for producing distinct symbol keys. The [index change](https://github.com/mech-lang/mech/commit/202b9853024d865038da1742dc4db1ddc144edbf) and alphabet changes are tested together at the recorded compiler revision.
