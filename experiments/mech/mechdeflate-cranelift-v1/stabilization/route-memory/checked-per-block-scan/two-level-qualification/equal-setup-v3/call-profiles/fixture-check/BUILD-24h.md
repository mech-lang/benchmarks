# Cover each byte range with the largest fitting integer word

The [short panel](short24/README.md) found a stable 30 ns group on check24g. Its membership depends on both copies. Change only the common short-copy primitive and add its direct guard test on top of [check24g](BUILD-24f.md). This trial tests whether the timing split persists with one coverage rule for both copies.

For a nonempty range shorter than two 64-bit words, the largest integer word fitting the range covers more than half of it. The first and last such words therefore cover the entire range. When they overlap, each writes the same bytes to the shared positions. Reads and writes stay inside the two admitted regions. An empty copy never touches either pointer. A single byte needs only one store. The old routine combined a halfword and an optional trailing byte for the narrowest ranges. Neither rule examines data, codec constants, function names or fixture identities.

Keep exactly the same Mech objects, proof checks, invocation limits, work policy, lease lifetime, wrapper, C peer and consumer. Use the separate link against f8ee48d4e1 and the same engine dependencies with MECH_INLINE_OWNER_RECORDS=12. Preserve all [transfer checks](BUILD-24f.md) and debug-assertion native tests. Test 1,024 combinations of source and destination offsets and extents against an ordinary checked slice copy with both guards intact, plus a null empty range.

On the M1, after tests exit and the worker and archive are committed in [the pin](check24h/pin.json), run the [matched fixture plan](PLAN.md) once and replay all 328 rows in a new folder. Compare default and tuned 17 and checks 23d, 24f, 24g and 24h. Keep every change in both peers, including process CPU, threads and losses. A v3 or paired failure still counts against progress. Then run the same [length panel](short24/PLAN.md) in both orders using the new executable. Retain all 544 measurements and compare the 40 affected cases and the 232 other reuse cases. This trial cannot establish the exact hardware cause. It cannot replace full validation including Silesia, independent runs or ownership review.

```sh
python3 -B compare17.py results24h check23d check24f check24g check24h
python3 -B paired_rounds.py rounds24h check23d check24f check24g check24h
cd short24
python3 -B repeat.py collect check24h BASE raw24h
python3 -B repeat.py replay check24h raw24h results24h
python3 -B show.py results results24h
```
