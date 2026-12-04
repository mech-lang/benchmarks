# Checked collection composition on M1

All eight v6 programs executed from source and decoded bytecode at the tested compiler. Each form passed 32 normal calls, five native failure and recovery cases, a skipped invalid child range, and both overflowing requirements checks. Source and decoded objects and contracts match. [Linked output](checks/composition.log)

The v4 and v5 compatibility runs executed 52 original objects and reproduced all 160 artifact files. [v4 results](checks/collections.log) · [v5 results](checks/typed.log)

The v3 selection also passed, reproducing all 50 files after linking its original objects. The canonical census has 121 eligible builder layouts and 107 collection occurrences that still require enclosing Tail progress. Canonical counts match the parent. Peak RSS for the complete destination selection was 2.90 GiB. [Inventory](encoder-admission-inventory.json) · [Destination checks](checks/destinations.log)

All 90 original v1–v5 objects have now executed, and all 258 historical artifact files match the frozen receipt byte for byte. The bounded-memory selection and final library and repository checks are in progress. [v1 results](checks/finite.log) · [v2 results](checks/iteration.log)
