# Testing the packed match result directly

The search result is zero when the chain produces no candidate.
A successful result stores the remaining visits above bit 15.
Two or more visits remain exactly when the packed word is at least
131,072. The word-guard version shifts out the budget only when
continuing the search. The second version also moves extension and
match selection onto the successful branch.

The model tested all 1,146,881 packed results covered by the two
visit budgets. Both compiled builds preserved all 81 fixture streams
and destination prefixes, and matched libdeflate byte for byte on
all 12 Silesia files. Independent inflation recovered every input.

| Five-file build | Candidate | Paired Mech | libdeflate | Change vs Mech |
| --- | ---: | ---: | ---: | ---: |
| word-guards | 1.801019 s | 1.788374 s | 1.249592 s | +0.71% |
| early-advance | 1.770517 s | 1.788628 s | 1.248678 s | -1.01% |

The paired Mech build used the qualified source with its
unweighted compiler settings. Each traversal used all six actor
orders.

[Timing summary](summary.json) · [Raw timings and correctness checks](observations.json.gz) · [Build inputs](sources.tar.gz) · [Packed result model](check-result.py)
