# Level 6 combined suffix distance bound

The Mech trial computed the smaller of the suffix position and the
maximum legal match distance before entering the predecessor loop.
One distance comparison replaced two source-level comparisons.
The Cranelift driver and compiler settings were the same as those
used for the [qualified worker](../../window-suffix-monotone/README.md).

Mech took **2.862 s**, 1.00% more time than the paired
qualified worker at **2.834 s**. Pinned libdeflate took
**1.874 s**. All 12 Silesia streams matched libdeflate byte for
byte, totaling 67,509,984 bytes. The compiler logged
863 proved unsigned checks
for the trial and 865 for
the qualified worker.

The timings cover all six actor orders in each traversal. Corpus time
averages the sums of the per-file medians. The existing worker remains
the qualified result.

[Per-file timings and build hashes](summary.json) ·
[All timing blocks and stream hashes](observations.json.gz) ·
[Mech source](source.mec.gz) · [Source generator](prepare-window-distance-limit.py)
