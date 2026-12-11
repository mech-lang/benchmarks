# Record Level 6 checked library emission under the v9 work cap

[Compiler 6b12177699](https://github.com/mech-lang/mech/commit/6b1217769906743dd43c2ebbf82c60fdc71fb117) accounts for all 691 loop obligations and 71,769 reachable actions. [Build and selection result](summary.json) · [Compiler log](stderr.gz)

The standard CLI emitted a standalone Level 6 library with the winning source. Its object contains 1,101 v9 work records for 10,640 live selected expressions. The unchanged runtime limit is 2,048. The [independent check](compare-work.py) read the object back from the static archive, verified the fixed charge, and compared 94 pairs of input and prefix lengths, including 24 overflow refusals. All matched. [Boundary results](work.json) · [Package manifest](manifest.json)

All 30 invocation and 126 checked-entry tests passed. The trial and reviewed patches differ only in the new test fixture, which assigns the second row its six-word offset. This is the standalone development check. The clean release replay and combined package have separate identities.
