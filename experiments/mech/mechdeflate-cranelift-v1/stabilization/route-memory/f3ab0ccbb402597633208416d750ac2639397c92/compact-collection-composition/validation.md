# Checked collection composition on M1

All eight v6 programs executed from source and decoded bytecode at the tested compiler. Each form passed 32 normal calls, five native failure and recovery cases, a skipped invalid child range, and both overflowing requirements checks. Source and decoded objects and contracts match. [Linked output](checks/composition.log)

The v4 and v5 compatibility runs executed 52 original objects and reproduced all 160 artifact files. [v4 results](checks/collections.log) · [v5 results](checks/typed.log)

The v3 selection also passed, reproducing all 50 files after linking its original objects. The canonical census has 121 eligible builder layouts and 107 collection occurrences that still require enclosing Tail progress. Canonical counts match the parent. Peak RSS for the complete destination selection was 2.90 GiB. [Inventory](encoder-admission-inventory.json) · [Destination checks](checks/destinations.log)

The remaining v1 and v2 runs and the focused library checks are in progress.
