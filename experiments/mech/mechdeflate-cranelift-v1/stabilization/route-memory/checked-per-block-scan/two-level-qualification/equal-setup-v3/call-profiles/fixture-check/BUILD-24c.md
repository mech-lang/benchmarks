# Separate checked lease and owned invocation entries

On the M1, measure [check24c](check24c/changes.patch) and then [check24e](check24e/changes.patch). Use the same runtime, allocator and checked 17 objects as [check23d](BUILD-23d.md). Neither build reserves ledger IDs in advance. Compare with check23d and the two [identity experiments](BUILD-24.md) using the same [fixture procedure](PLAN.md) and [paired audit](rounds23/README.md). Check24d was an untimed duplicate of the check24c source from a failed edit. It supplied no observations.

## Hypotheses

The check23d entry preserves all six fields of the original loans while calling the projection. It must be able to invoke the ordinary path after a refusal. Check24c keeps those fields at the caller instead. Its checked Rust entry returns a small view in registers or declines with the previous owner intact. On a decline the caller invokes an independent Rust entry that validates the full arguments and owner tag again and executes the ordinary path without retrying the projection. The compiler can then shorten the live ranges of the six loan fields in the first entry. The linked arm64 stack frame for the lease attempt falls from 272 bytes to 176 bytes. Account for extra checks on a refusal in the larger cases.

Check24e additionally flattens the owner states to empty, leased and owned. Either live state has the same visible loan. The header checks for either live tag, and the Rust release function drops the matching private payload. The public C11 and C++11 interfaces retain the mixed call and function pointer behavior. The matching internal entry signatures and header layout would need review before release.

## Reproduction

Each patch applies independently to f8ee48d4e1. Use the separate runtime link with MECH_INLINE_OWNER_RECORDS=12. Check both archives with the public consumer, differential capacity and denial tests, concurrent setup, shared context, mixed symbols, result lease teardown and both range tests. Before timing, pin both workers and verify the program, peer, allocator and runtime hashes against check23d. Retain the same 81 fixtures in both policies at each level and both alternating controls. Collect each build once, with all other builds and experiments stopped. Independently replay and compare exact ledgers in a fresh directory.

```sh
python3 -B compare17.py results24c check23d check24 check24b check24c check24e
python3 -B paired_rounds.py rounds24c check23d check24 check24b check24c check24e
```

Keep elapsed and process CPU, thread counts, every regression and verdict change. Review the nine short calls separately. Require gains to hold under both timing summaries. No full-file results will be inferred from fixture measurements.
