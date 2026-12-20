# Reserving work-ledger identities under an exclusive lease

Compare [check24](check24/changes.patch) and [check24b](check24b/changes.patch) in that order on the Apple M1, one run each. The baseline is [check23d](BUILD-23d.md), which passed 311 of 324 fixtures by both [v3](../../PLAN.md) and [paired difference](rounds23/README.md). Keep both verdicts for each comparison and require both when evaluating any gains over that trial. Continue to report default and tuned 17 separately.

## Changes

The linked entry on check23d took a global compare-and-exchange for a unique ledger ID and a separate atomic swap for an exclusive output buffer. On check24, acquire the buffer before prepaying for the scalar projection. Its backing holds a range of unused IDs. The first call takes one ID. Further refills claim at most the native word size in bits, using the ordinary root counter with a shorter final reservation at exhaustion. No number repeats or wraps. A retained result keeps the backing unavailable. A declined call drops the lease and falls through to the checked adapter. A busy slot never runs the projection. Each call still checks the active scope and prepays the entire bound before executing any projection. The memory account includes the larger backing. There is no stored work balance or output cache.

Unused IDs retire with their slot, which can exhaust the numeric namespace sooner. The adjustment also extends the lease across scalar work and may increase contention. Both effects matter when considering adoption. This is a diagnostic trial.

On the linked check24 worker, the success path constructs and drops an unused identity-exhaustion error. Check24b constructs that error only on a failed request. Confirm this in the two linked workers. No projection, caller or tuning changes between them.

## Verification

Apply each complete patch separately to f8ee48d4e1. Use the independently linked runtime, host and release compiler procedure of [check19b](BUILD-19.md) with MECH_INLINE_OWNER_RECORDS=12. Verify the Mech objects, allocator, wrapper, matching C11 header and C peer against check23d. The diagnostic package still needs an integrated compiler rebuild before qualification. The pins identify the exact measured workers, toolchains and host.

Use the [fixture protocol](PLAN.md) with its public, differential, shared, concurrency, lease, mixed C11 and C++11, range and joint argument checks. Exercise the native tests with overflow checks and debug assertions. Also run [leaf_ids.py](leaf_ids.py) on the measured root debit and range implementations using the corresponding release archive dependencies. Include concurrent ordinary and grouped claims, exhaustion, active scopes, limits and post-exhaustion use of already issued IDs. The extracted unit only uses the first part of work/mod.rs, leaving two later imports unused.

Run both trials without any concurrent compilation, test or measurement. Keep all 81 fixtures at both levels with both setup policies plus both alternating controls. Replay each raw transcript into a fresh directory and compare the ledgers byte for byte. Compare both peers' elapsed and process CPU, threads, every timing change, the nine short reused rows, and changes in all fixture decisions. Include negative results. Use separate output paths for the two scripts.

```sh
python3 -B compare17.py results24 check23d check24 check24b
python3 -B paired_rounds.py rounds24 check23d check24 check24b
```

Do not update full-file results from this fixture screen. Silesia still requires a full run of the selected integrated build.
