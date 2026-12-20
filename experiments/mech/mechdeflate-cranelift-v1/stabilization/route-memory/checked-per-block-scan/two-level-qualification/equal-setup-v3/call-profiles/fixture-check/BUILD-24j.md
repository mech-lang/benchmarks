# Acquire the previous owner's publication on the final drop

The [three short-copy comparisons](rounds24i/README.md) found about 30 ns for some short calls with a two-owner lease, even with standard Rust slice operations. The Arc control remained near 16 ns. Return to the exact [check24g](BUILD-24f.md) implementation including its original copy routine. Change only how the two-owner handle synchronizes drops. Use the [full patch](check24j/changes.patch) on f8ee48d4e1.

## Ownership reasoning

The live context is the only acquisition source and must stay alive throughout acquisition. Each successful acquisition changes the flag from one owner to two with acquire ordering. An attempt against a retained lease cannot access the bytes. For any two owners, the first drop exchanges the flag to one with release ordering, publishing its last access. It touches no further storage. If the remaining owner is the context, a new successful acquisition observes that release before using the bytes. If the remaining owner is the lease, no new acquisition is possible.

If the exchange instead sees one owner, no acquisition can race that final drop. Its read of the preceding release on the same atomic, followed by an acquire fence, orders the previous owner's accesses before destruction. If there has never been another owner, there is no previous publication to acquire. Only this last owner reconstructs and frees the original allocation. The single-drop and once-only transfer obligations for the raw pointer remain essential. A race test alone cannot establish their validity. This change requires independent review.

The [original](check24j/checks/drop-check24g.s) and [new](check24j/checks/drop-check24j.s) linked M1 disassemblies show the exchange at the same address. The new exchange uses release ordering. The fence occurs after the nonfinal return. The extra instruction also shifts the start of the subsequent lease entry from 0x100008294 to 0x100008298. A timing difference cannot isolate the hardware effect of the exchange from the layout change.

## Measurements

No new compiler rule, runtime predicate, work policy or memory allowance. Keep the original program objects, wrapper, headers, allocator, caller, C peer, old header and external transfer tests, capacities, work and memory denials, overlapping context calls, lease races and selected native tests with debug assertions. Use the same separately linked wrapper, engine dependencies and MECH_INLINE_OWNER_RECORDS=12. After the tests exit and the [hashes](check24j/pin.json) are committed, run one [matched fixture comparison](PLAN.md) on M1. Include 324 fixture comparisons and four alternating controls. Keep all gains, losses, process CPU, threads and both scoring rules. Report a gain only if both measures pass. Then repeat the [short panel](short24/PLAN.md) in both orders, retaining all 544 rows and changes relative to check24g. Keep the same groups of 40, 88 and 144. Replay raw data to independent directories. The experiment cannot substitute for a release build, full Silesia comparison or M3 and blind tests.

```sh
cd short24
python3 -B repeat.py collect check24j BASE raw24j
python3 -B repeat.py replay check24j raw24j results24j
cd ..
python3 -B compare_copies.py 24j
python3 -B compare_copies.py 24j --verify
```
