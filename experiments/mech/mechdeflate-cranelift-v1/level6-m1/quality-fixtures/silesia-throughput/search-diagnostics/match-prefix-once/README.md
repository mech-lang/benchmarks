# Separating the first prefix search

Once a four-byte prefix matches, the remaining visits can use the
suffix loop. The native trial split these paths for the initial probe
while preserving candidate order and the existing visit budget.
Applying the split to the generic probe exceeded the planner's
8,192-block limit, both alone and with the initial probe split.

The initial probe build passed inflation and destination-prefix
checks on all 81 fixtures. Each of the 12 Silesia streams matched
libdeflate byte for byte. The five-file screen averaged
1.837191 s for the candidate,
1.789585 s for the unweighted Mech build of the same source,
and 1.248647 s for pinned libdeflate.
The split took 2.66% longer than paired Mech.
Both traversals used all six actor orders.

[Summary](summary.json) · [Observations](observations.json.gz) · [Build inputs](sources.tar.gz)
