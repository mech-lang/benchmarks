# Check private and ordinary read identities through selection

[Compiler af4e669a45](https://github.com/mech-lang/mech/commit/af4e669a457788716dae1af9a9843b2f1ab7c9ba) accounts for all 691 loop obligations and 71,769 reachable actions. [Build and selection result](summary.json) · [Compiler log](stderr.gz)

The combined compiler contains the [shared graph change](https://github.com/mech-lang/mech/commit/47246ec620e88fbf8eac19e6dcecfcb8493cac59) and the subsequent private read change. The boundary test checks both read roles. The complete source reached machine-code validation, passed the duplicate marker check, and stopped at a packed load originating at source site 42877. The log retains this refusal.
