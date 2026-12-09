# M1 writer lowering and packed tally checkpoint

The standard M1 release CLI at `bf9383d37b9859e5f5828304651cde583145edc9` has SHA-256 `663c087005d3fdc5d06c1b05ae37f1b3138820d5f307e1985ecb6678f3a960d3`. All 110 regression checks passed. All 12 regenerated v8 artifact identities match the sealed map. [Build and test outcomes](result.json), [regression logs](regressions), [v8 map](observed-v8.json)

Frozen Level 12 covers 76 of 81 invocation bounds and 484 of 606 local effects. The packed tally proves every selected token fits within the remaining block, and the precode trim traces its current permutation to the unchanged carried row. The next uncovered loop is scope 69 at 6992. The original and decoded proofs agree, including the targeted refusals. [Packed tally](source-and-decoded/packed-tally.json), [precode trim](source-and-decoded/precode-trim.json), [mutation logs](source-and-decoded)

The Level 6 block screening reuses one proved current span for the sampled and anchor paths. The replay checks that each active span is wide enough for the actual subtraction and that the sparse result feeds the second anchor's decision. The focused inventory covers 49 of 214 scopes and 2,283 actions, with 35 separately bound writer effects. [Block screening replay](source-and-decoded/level6-block-screening.json.gz), [remaining inventory](source-and-decoded/level6-remaining-inventory.json)

The two reduced writers pass the selected 256-element zero-allocation check. Both stop at a retained store with no selected effect binding. The reduced scan uses its pinned AArch64 layout and proceeds into ordinary SSA lowering, where 1,604 of 2,033 statically eligible requested direct homes pass the final dominance proof. [Standard reduced builds](capture)

Three separate scratch replays narrow the positional profile conflicts. Omitting the direct-home request reaches an out-of-range controller boundary. Omitting the controller and continuation windows as well reaches the full-source root tail extent check. The original build uses the pinned configuration. [Isolated replay logs](diagnostic)

The six standard encoder commands returned exit 1. The relocated row-join witness remains the last qualified C11 archive. Production API qualification and both timing campaigns remain open. [Witness receipt](../production-source-d4047bb/witness/verified.json)
