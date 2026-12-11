# Record clipped lookahead and aligned history checks

The [release compiler](https://github.com/mech-lang/mech/commit/b80db6ffeb64408e6e3c9fce51b61fd02979ba51) covered 664 of 691 loops including 5 inactive, and 71,360 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B check-seek.py CHECKOUT COMPILER NEW_DIRECTORY`. The original proves three aligned history fills, each with twelve reads, plus 21 reads in each of the two medium search paths and one on the literal tail. Thirteen single changes exercise fence alignment, reserve, stale progress, both incoming counter edges, predecessor order, available bytes, and carried results. The standard request still reports 27 uncovered loops and 409 uncovered operations.
