# Verify both interior span checks and their independent failure cases

The [release compiler](https://github.com/mech-lang/mech/commit/baae75a5ac0d7e889631585afb10f86f2313566b) covered 493 of 691 loops including 1 inactive, and 69,903 of 71,769 reachable actions. The standard compact-library request refused the remaining obligations. See [summary](summary.json) and [local mutation results](controls/results.json).

Run `python3 -B check-interior.py CHECKOUT COMPILER NEW_DIRECTORY`. A 511-byte minimum loses only the sample proof and 32 reads. A six-byte minimum or inclusive boundary cut invalidates both scans and all 48 reads. The production inventory identifies the next unresolved trailing byte separately from the fixed-entry report.
