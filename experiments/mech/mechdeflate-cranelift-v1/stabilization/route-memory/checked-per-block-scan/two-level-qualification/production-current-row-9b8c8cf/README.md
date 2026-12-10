# M1 publication and current row checkpoint

The standard release CLI built at `9b8c8cf3ec7d2635c9f78a2340eacb873212989a` passed 118 local checks across the five retained suites. All 12 regenerated v8 artifact digests match the seals. [Checkpoint results](result.json) · [Compiler review requests](compiler-reviews.txt)

| Build | Standard M1 result |
| --- | --- |
| Reduced scan | Source certificate covers all 35 loops and 288 local effects. Selected validation refuses the current publication word binding. |
| Reduced literal writer | Source certificate covers 10 scopes and 740 reachable actions. Selected validation refuses the current publication word binding. |
| Reduced stored writer | Source certificate covers eight scopes and 356 reachable actions. Selected validation refuses the current publication word binding. |
| Frozen Level 6 | The standard replay records sampled history and dense continuation proofs. Whole-entry admission stops at the stored-block copy and publication accounting obligation. |
| Frozen Level 12 | Source bounds cover all 81 invocation scopes and 513 of 606 local effects. The first remaining source effect is the current initialized U32 tally row at site 3575. |
| Combined package | Admission stops before object publication. |

The first two [earlier candidates](earlier-candidates) retain all six replays each. The initial span candidate panicked on a retired SSA value in both reduced writer builds. The second candidate removed the panic and exposed a normal selected operand refusal. It also caught an arithmetic error in a new test expectation. The current checkpoint corrects that expectation, and the correlated phase-work regression passes.

The [source and decoded receipts](source-and-decoded) independently exercise the final writer row, payload and flush bounds, and parser node effects. The standard replays are recorded in [capture](capture). These checkpoints produced no encoder archive, C11 encoder result, or archive-bound compression timings. [Last completed v9 milestone](../production-source-d4047bb/witness/verified.json)
