# Record 107 additional bounded Level 6 reads

The [release compiler](https://github.com/mech-lang/mech/commit/2af8be8dc4c0aa49313556742ee7d6d658be0ea6) covered 617 of 691 loops including 5 inactive, and 70,958 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B check-probes.py CHECKOUT COMPILER NEW_DIRECTORY`. The original covers 69 clipped input bytes, 16 extended length selectors and 22 codebook reads. The damaged sources separately shift the length column, remove the eighth readable byte, test a different cursor, or shorten the reserved codebook.
