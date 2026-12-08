# Descending suffix search and native regions on Apple M1

The cursor variants subtract each predecessor gap from the remaining distance in the search window. The second variant uses the prepared suffix's nearest gap to skip checks of closer prefix candidates. Those visits still consume the original search depth. The model compared 164,080 searches, including seeded history, expired gaps, and positions around a ring boundary.

The compiler declined the first region boundaries because other branches entered the proposed region. It proved the adjusted boundaries for both hot search instances. The version with a resume edge required 16 captured values per instance. The wider version required 18 and returned its two normal results in registers. Both used an input packet because the captures exceeded the integer argument registers.

All four workers reproduced the 81 fixture streams and destination prefixes. The timing screen covered mr, sao, webster, and x-ray. All three actors in each trial reproduced the exact compressed streams and the verifier independently inflated them. Each traversal used all six actor orders. The table divides the average of the two traversal totals by the libdeflate time in that run.

| Candidate | Candidate / libdeflate | Paired Mech / libdeflate | Time change vs. paired Mech |
| --- | ---: | ---: | ---: |
| Descending search rank | 1.5722× | 1.5193× | +3.48% |
| Descending rank with a suffix cutoff | 1.7739× | 1.5216× | +16.58% |
| Native region with a resume edge | 1.6073× | 1.5294× | +5.09% |
| Native region including the prefix branch | 1.6357× | 1.5106× | +8.28% |

[Raw observations, settings, and byte checks](observations.json.gz) · [Source builder](prepare.py) · [Cursor verification model](check-walk.py) · [Native region builder](emit-regions.py) · [Qualified run](../../window-suffix-monotone/README.md)
