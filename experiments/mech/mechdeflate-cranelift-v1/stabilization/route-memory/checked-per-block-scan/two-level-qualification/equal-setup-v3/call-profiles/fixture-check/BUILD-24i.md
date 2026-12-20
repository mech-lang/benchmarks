# Standard slice copies for both leased spans

The [earlier copy trial](rounds24h/README.md) improved the fixture score while moving a roughly twofold slowdown to other short lengths. Test [check24i](check24i/changes.patch) against check24g and check24h. Start from check24g on f8ee48d4e1. The exclusive output uses ordinary Rust `copy_from_slice` for both ranges. The existing width-checked packed write remains between them. Remove the unused slice helper. The separate heap adapter still uses the original check24g primitive. No branch selects between these implementations by length, data or program. This control also tests whether a shorter entry offsets the two out-of-line calls visible in the linked worker.

Keep all validation and admission, work ledger, memory reservation, ownership, setup policies, wrapper, public header, allocator, Mech objects, settings, C peer and worker source as for [check24g](BUILD-24f.md). Use the same separate diagnostic link, MECH_INLINE_OWNER_RECORDS=12 and engine dependencies. Repeat the native tests and the same transfer, original header, concurrent, denial and capacity checks. The guard test unique to check24h is for code absent here.

Commit the executable and archive [hashes](check24i/pin.json) before timing. Once tests exit, on M1 run all 324 fixture comparisons and four alternating controls in the same order as the [matched plan](PLAN.md). Replay the raw records in a fresh directory. Compare against default and tuned 17, check23d, check24f, check24g and check24h. Keep the v3 score and the paired difference visible for each row. Require both for a gain. Keep all losses and CPU and thread measurements.

After the fixtures, run both directions of the [length and prefix panel](short24/PLAN.md) in order with the same pinned inputs. Report the earlier two slow groups separately from the remaining inputs. Retain all observations. These runs cannot qualify a release, establish the hardware mechanism, or settle the ownership review.

```sh
python3 -B compare17.py results24i check23d check24f check24g check24h check24i
python3 -B paired_rounds.py rounds24i check23d check24f check24g check24h check24i
cd short24
python3 -B repeat.py collect check24i BASE raw24i
python3 -B repeat.py replay check24i raw24i results24i
python3 -B deltas.py results check24g results24i check24i results24i/from24g.csv
python3 -B deltas.py results24h check24h results24i check24i results24i/from24h.csv
python3 -B show.py results results24h results24i
```
