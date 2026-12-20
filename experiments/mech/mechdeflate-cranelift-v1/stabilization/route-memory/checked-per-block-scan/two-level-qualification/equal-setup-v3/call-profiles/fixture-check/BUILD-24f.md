# Transferring ownership through a short view

Time [check24f](check24f/changes.patch) and [check24g](check24g/changes.patch) once each on M1, in order. Compare against [check24e](BUILD-24c.md), check23d and the last default and tuned 17 runs. Keep the original and paired timing summaries for every comparison. Only gains supported by both count as evidence of progress. Keep separate results for fresh and reused setup, always including validation, work, payload acquisition, view and release as in the [matched fixture plan](PLAN.md).

## Changes

The library owns an exclusive backing for a compiler-proved scalar append. Its payload is the first field of a C-layout allocation. On success the Rust entry transfers the pointer to that allocation together with the initialized length and capacity. The wrapper installs that lease in the slot. A release returns the pointer once to Rust. Tag and view checks use the same representation in both the C11 inline definitions and external versioned symbols. A failed projection or invalid receipt leaves the previous result untouched. The independent full path still validates its arguments. No changes to the Mech program, its settings, work or memory limits, peer or caller are permitted.

* Check24f transfers one strong reference to the backing using the standard Arc raw-pointer interface. Only the matching release reconstructs it. The reservation covers both counts and the storage.
* Check24g uses the two-owner mechanism from [the previous lease trial](BUILD-14.md), combined here with the direct transfer. During a call the context remains live. A successful exchange from one owner to two is the only way to acquire the output handle. The first of two drops publishes its last access and never touches the allocation again. Only the last drop reconstructs the original Box. Charge the exact storage including the atomic bit. A retained result still prevents another lease. Neither variant allows the result slot itself to act as a loan.

Both designs expose internal calls in a matched header and need safety review. There must be exactly one transfer and one release for every successful lease. A timing win alone cannot justify adopting the change.

## Tests and reporting

Apply each full patch separately to f8ee48d4e1 and use the same separate diagnostic link as [check24](BUILD-24.md). Set MECH_INLINE_OWNER_RECORDS=12. Verify the program objects, allocator, C peer and consumer source before timing. Pin both archives, headers, runtime libraries and executables. Run the native tests with debug assertions and integer overflow checks. Include the raw lease round trip, exact memory charge after context destruction, work limits, held leases, shared context calls, concurrent initialization, capacity and denial cases, mixed calls, both argument validators and threaded teardown. The engine dependencies are those of the earlier [work scope run](BUILD-19.md).

Compile [transfer.c](transfer.c) for C11 at O0 and O2 and for C++11 at O2 with warnings as errors. Test every mixture of direct and address-taken initialization, invocation, view, replacement, denial and release. Repeat with the original non-inline header as a binary compatibility check. A stress test cannot prove the absence of races.

Collect all 324 fixture rows and four alternating controls for each library after builds and tests exit. Do not run other benchmarks concurrently. Replay each transcript in a separate folder, compare ledgers byte for byte and retain all measurements, regressions and changed decisions. Include CPU, threads, and the nine short reused cases. Report both methods on all rows.

```sh
python3 -B compare17.py results24f check23d check24 check24b check24c check24e check24f check24g
python3 -B paired_rounds.py rounds24f check23d check24 check24b check24c check24e check24f check24g
```

An integrated release compiler build, complete v3 measurement including Silesia, M3 run and independent review remain separate requirements.
