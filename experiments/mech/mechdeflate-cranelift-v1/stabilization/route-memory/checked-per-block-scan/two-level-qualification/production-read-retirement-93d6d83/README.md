# Pruned reads and last-use retirement replay

The standard M1 release CLI built in 6m00s from compiler commit `93d6d8368a7cf3892bd0d1738e8693d882296775`. All 145 maintained regressions and 15 additional owner, frame, and route checks passed using its artifact catalog. All 12 sealed v8 artifact hashes matched.

The reduced scan stopped at a read that had moved into an outlined continuation. Frozen Level 12 and the combined build stopped at site 4850 after the rematerialized shift checks. The reduced stored and literal builds stopped on the exact owner at their first selected retirement. Level 6 stopped in source admission.

All six archive attempts refused. This receipt contains the actual compiler reports and leaves the prior performance claims attached to their original artifacts.
