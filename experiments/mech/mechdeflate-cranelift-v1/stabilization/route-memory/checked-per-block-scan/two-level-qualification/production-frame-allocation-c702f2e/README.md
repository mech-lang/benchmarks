# Checked allocation through the current heap frame

The normal M1 CLI built successfully from `c702f2efc02aeba3ff7a263fb1aa989c6904e4be`. The reduced scan, frozen Level 12, and the combined build passed their previously identified folded-owner checks through the existing literal allocation stubs. Each then encountered a selected indexed-read check on a later source site.

All six package attempts returned exit 1. The reduced writers still contain earlier unbound inline owner effects, and Level 6 still lacks a complete source certificate. A production archive and timing records remain pending.

The focused executable passed 73 checked-entry, five owner-count and one frame-slot tests. Its frame-slot mutations cover the wrong heap and an input slot escaping into the selected return.
