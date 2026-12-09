# Packed width assignment and scan carry

The standard M1 compiler consumes the width walkers and their symbol
updates in all three frozen Level 6 call sites. The first open Level 6
edge is `2547 → 2546` in canonical code initialization. The reduced
driver reaches `1035 → 1034` in the same helper.

The Level 12 caller, ordinary continuation, cache append budgets,
checkpoint and suffix copy discharge the packed-skip entry premises.
The report binds the reset and rewind row/pointer pairs to the returned
scanned cursor. It charges at most one advance and one rewound group and
257 copied cache entries per input byte. The selected-code and heap work
for the enclosing entry are still open at `476 → 475`, which the combined
command surfaces as well.

The relocated alphabet C11 witness passed. All 21 focused tests passed,
including final-byte skips, the nonempty carry, and altered reset and
source index cases in the scan proof.

    bash replay-frontiers.sh /path/to/mech /path/to/release/mech /path/to/new-results alphabet-witness
    python3 -B verify-tree-scan-slice.py /path/to/new-results tree-scan-slice-d8d882b
