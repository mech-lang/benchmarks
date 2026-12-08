# Level 6 literal groups from prepared predecessor links

The Mech variants use the prepared predecessor distances to skip
positions after a failed match probe. The direct version reads four
successive links. The cached version stores an activity mask during
window preparation. Both count each skipped byte as a literal.

The new loop stops at the first possible match, at a window boundary,
or at the current scan limit. It reads a grouped index only when the
range is prepared. All 81 fixture streams and 12 Silesia streams
matched the [qualified worker](../../window-suffix-monotone/README.md).
Independent inflation and destination-prefix checks passed.

| Variant | Candidate | Paired Mech | Pinned libdeflate |
| --- | ---: | ---: | ---: |
| Direct | 2.925 s | 2.835 s | 1.874 s |
| Cached | 3.541 s | 2.835 s | 1.873 s |

The timings use the averages of the sums of per-file medians in the two
traversals. Each traversal uses all six actor orders. The previous
worker remains the qualified result.

[Per-file timings and build hashes](summary.json) ·
[All timing blocks and stream checks](observations.json.gz) ·
[Source generator](prepare-window-literal-groups.py) ·
[Direct source](direct.mec.gz) · [Cached source](cached.mec.gz)
