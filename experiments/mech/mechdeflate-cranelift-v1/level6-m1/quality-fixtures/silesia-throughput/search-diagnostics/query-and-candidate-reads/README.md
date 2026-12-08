# Placement of query and candidate reads

The qualified source map identifies bounds reloads at the
query-word and candidate-prefix reads. The query variant reads
the word on the path that already admits at least five input
bytes. The comparison variant checks the candidate prefix in the
same state as its suffix, then carries the match decision. The
guarded version also bounds the distance before deriving the
prior position. [Qualified source map](../qualified-source-map/README.md)

| Read placement | Mech seconds | Paired incumbent seconds | Elapsed change |
| --- | ---: | ---: | ---: |
| Query word on its admitted path | 1.061795 | 1.059945 | +0.17% |
| Query word and earlier candidate comparison | 1.065849 | 1.060362 | +0.52% |
| Earlier comparison and guarded subtraction | 1.077356 | 1.059940 | +1.64% |

The screen covered `mr`, `sao`, `x-ray`, and `webster` with all
six actor orders per traversal. The time is the average of the
forward and reverse sums of per-file medians. All three candidates
reproduced the four libdeflate streams and all 81 incumbent fixture
streams. Independent inflation and destination-prefix verification passed.

[Timings and compiler counters](summary.json) ·
[Observations, source snapshots, and build settings](observations.json.gz) ·
[Source generator](prepare-read-placement.py)
