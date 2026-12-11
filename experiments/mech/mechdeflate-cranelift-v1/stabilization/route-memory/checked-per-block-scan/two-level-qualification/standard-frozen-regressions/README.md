# Standard M1 local regression results

The release compiler at `0fc7e42d` passed all 180 retained checks. The source and decoded literal-terminal cases passed with two positives and five targeted mutations each. The 12 fresh v8 digests agree with the sealed map, and the three negative verifier checks rejected the altered reads and digests.

| Suite | Passed |
| --- | ---: |
| Focused proof checks | 26 |
| Checked-entry tests | 113 |
| Invocation tests | 29 |
| Linked tests | 5 |
| Packaging tests | 7 |

The separate selected-work filter passed 44 tests already represented in the checked-entry suite. The original isolated probes could no longer import the integrated compiler modules. Their initial build errors are retained. The maintained harnesses now use the standard artifact catalog to compile the actual test crate and inspect local writer proofs from the complete compiler.

Run the [literal-terminal replay](../header-resource-slice-a9e83d2/stored-writer/replay-literal-terminal.py) with `--artifacts` pointing to the standard Cargo JSON catalog. The [selected-work replay](../header-resource-slice-a9e83d2/selected-work/replay.py) accepts the original checkout, catalog and fresh output directory arguments.
