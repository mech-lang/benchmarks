# Test the width of the atomic owner flag

On the [short panel](short24/README.md), a two-owner lease took around 30 ns on 40 of 272 reuse measurements. The remaining 232 took about 16 ns. Changing the copies [moved the slow cases](rounds24h/README.md). Changing drop ordering [kept them](rounds24j/README.md). Check whether the split persists with the original copies and ordering when ownership is exchanged with a naturally aligned machine word.

## Invariants

Apply the [full patch](check26/changes.patch) to f8ee48d4e1 and use the [same build procedure](BUILD-24f.md) as check24g. The only source difference from that trial is the flag representation in the generic leased backing. A zero word encodes the one-owner state and a one encodes the two-owner state. Creation starts with one owner. Only a live context can issue a lease and only a successful acquire exchange can change one owner to two. Dropping either owner exchanges back to the one-owner state with acquire and release ordering. A drop that finds a single owner destroys the allocation. The context must remain live throughout any acquisition. Retain the full allocation charge based on the type size and all work debits, including per-call ledger identity allocation.

Compare the machine instructions for acquisition and release with the byte version. Code placement and compiler scheduling can also change. Even if the slow group moves, the experiment alone cannot establish a hardware cause. Keep the internal ownership and C interface experimental pending safety review.

Run the existing debug-assertion and overflow-checked native tests plus the capacity, preserved-denial, budget, concurrency, drop ordering, mixed C and C++ linkage, original header and argument checks before timing. Require identical Mech objects, allocator, generated header, wrapper, engine and C peer. Freeze the [worker and library](check26/pin.json) in Git.

## Measurements

Run once on the M1 after tests exit. Retain [both setup policies](PLAN.md), all 81 fixtures per level and both alternating controls. Next run [both length orders](short24/PLAN.md) with the pinned inputs. Keep all times for both peers and the joint result under v3 and the signed paired median. Report the original 40 slow rows, the 88 affected by the copy change, the remaining 144, and all new regressions. Compare every time with default 17, tuned 17, the Arc control and the byte flag. Include total CPU, elapsed time and thread count. Replay both sets in fresh directories and require matching ledgers.

```sh
python3 -B compare17.py results26 check23d check24f check24g check24h check24i check24j check26
python3 -B paired_rounds.py rounds26 check23d check24f check24g check24h check24i check24j check26
cd short24
python3 -B repeat.py collect check26 "$BASE" raw26
python3 -B repeat.py replay check26 raw26 results26
python3 -B deltas.py results check24g results26 check26 results26/from24g.csv
```
