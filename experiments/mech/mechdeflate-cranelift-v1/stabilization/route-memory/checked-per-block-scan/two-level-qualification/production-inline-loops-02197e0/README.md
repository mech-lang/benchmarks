# Selected source loops through normal inlining

The M1 release CLI built successfully from `02197e05142eea56a92b8c639656781ba174167e`. It kept the two preselected private bodies inlined for the frozen Level 12 build. The frozen entry and the combined builder advanced from an unaccounted generated cycle to validation of a packed range.

All six attempts returned exit 1. The reduced scan, frozen Level 12 and the combined builder stopped at their selected packed reads. The reduced writers retained earlier unbound owner loads. The frozen Level 6 source certificate remains incomplete. This checkpoint produced no archive or measurements.

The focused diagnostic build includes the inliner changes and the first local packed-address change. Its checked-entry, inliner and owner-count tests passed. The exact standard release build and diagnostic test boundaries appear in the adjacent records.
