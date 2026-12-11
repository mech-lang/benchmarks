# Check fixed Huffman workspaces and invariant class strides

The [release compiler](https://github.com/mech-lang/mech/commit/634906d37163d04683ee66dd50636c2d4d1e9632) covered 577 of 691 loops including 5 inactive, and 70,335 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B check-buckets.py CHECKOUT COMPILER NEW_DIRECTORY`. Six independent alphabets pass gathering, partitioning, sorting, tree merges, length counting, width placement and code starts. Five controls cover a non-decreasing insertion, shifted predecessor, missing high count, wrong width base and a [changing stride](https://github.com/mech-lang/mech/commit/d46de6712a49c2147e2244269cbe7f26239a1c0c). The replay covers 64 additional loops and 248 additional actions.
