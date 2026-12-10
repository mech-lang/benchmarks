# Production row and index replay

The standard M1 release CLI built in 5m04s from compiler commit `29ffdbdf69688da13c3316adfa7b5e43c13ffa2e`. This run preserves the six build exit codes and original compiler reports.

The reduced scan reached a selected read elimination that still needs a proof. Frozen Level 12 and the combined build reached the retained read at source site 7767, after the merged row and static table address checks. Both reduced writers stopped on inline owner effects. Level 6 stopped in source admission.

All six package attempts refused. No production archive or new timing was generated.
