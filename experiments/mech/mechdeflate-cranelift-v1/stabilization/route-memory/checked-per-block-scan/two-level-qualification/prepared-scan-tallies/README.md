# Prepared scan frequency proof

The checked compiler finds the exact literal increments on skipped and deferred bytes, the length and distance symbol increments on an accepted match, and the branch that keeps lookahead inside the live phase. It also establishes where the next iteration takes the frequency row and observation count. [Compiler change](https://github.com/mech-lang/mech/commit/d8913859e9588333be627de0b8469a3a07391097)

The frozen Level 6 source and its decoded bytecode yielded the same proof and the same selected Cranelift object. The frozen Level 12 build and the frozen Level 6 build both matched the previous selected objects byte for byte. Altering the prepared lazy scan to add two observations in place of one refused the new proof. [Proofs and object checksums](admission.json)

The published archive timing records remain the [standard archive timings](../checked-history-workers/README.md#standard-archive) and the [matched fixture comparison](../live-prepared-groups/README.md#matched-fixture-warmup-for-the-published-archives). This proof checks the tally operations required for applying prepared groups. The existing checked library still runs the ordinary match scan.

The commands here record the M1 build paths and artifact input identities. The [previous build](../checked-history-workers/README.md#rebuild) describes how to recover the frozen encoder sources.
