# Checked unsigned row collections on Apple M1

Tested compiler `debc1184a893f44c269ec00f4258f7f068285ab2` at tree `213e520d94545ec7f45d3220b66200b074d34805`, including #1016 at `fc862aaca3e2a39da56f64722867704992e418c5`. [Tested compiler](https://github.com/mech-lang/mech/commit/debc1184a893f44c269ec00f4258f7f068285ab2) · [Frozen parent](https://github.com/mech-lang/mech/commit/fc862aaca3e2a39da56f64722867704992e418c5) · [Parent validation](https://github.com/mech-lang/benchmarks/blob/65e3c210ffaf0c45af1b4b2348d65a3c889878d3/experiments/mech/mechdeflate-cranelift-v1/stabilization/route-memory/19dd8c16c9a2621d8c27d03fc9f8e4fad4aa7266/compact-checked-collections/validation.md)

Apple M1, arm64, macOS 15.6.1, nightly-2026-03-03. The release tests used the locked offline dependency graph, one Cargo build job and serialized observers. The runtime-only feature check used the same locked offline dependency graph. Exact settings and hashes are recorded alongside the raw logs. [Receipts](receipts.json) · [Host](host.json)

To replay the checks, use the tested compiler checkout and the pinned benchmark parent. In each recorded command, substitute local paths for the compiler target directory, the benchmark checkout and its retained inputs, and the writable results root and exports.

## Linked execution and ownership

All 15 programs executed from source and decoded bytecode. Each form ran 69 normal calls, 10 native failures and their retries, and a preflight overflow. Both forms produced byte-identical objects and contracts. Selected code sizes were 792–1,540 bytes and native stack bounds were 224–368 bytes. The linked host contained the runtime-only library. [Linked log](checks/typed.log)

Every normal call had an 8 MiB memory account and the exact computed work and stack limits. Requirements and the work/stack denials attempted zero allocations. The successful debits match the visit count in elements and the selected result width. Auxiliary lengths 1 and 4,096 gave the same output and work for every paired case. The source form and decoded form had 14 canonical empty results each. Largest retained capacity was 65,536 bytes. In every case, allocated bytes minus freed bytes matched the retained account and dropping the result returned the account to zero. [Per-call receipts](receipts.json)

For U16, U32 and U64, the first-allocation denial, four-to-five growth denial and late arithmetic overflow returned their canonical native status and origin. Growth and late overflow freed each width’s full initialized prefix and all new backing. The invalid inclusive U64 range prepaid the zero-visit amount and returned its range preparation origin. Each failure preserved the previous publication and its capacity claim, and the same meter and account admitted the retry. [Failure and retry observations](checks/typed.log)

## Historical compatibility

Each original object was linked and executed before candidate re-emission. The parent’s receipt was used to validate all 166 raw artifact hashes before the linking runs. Every original artifact matches its re-emitted bytes. The four configured import hooks refused before linking when the receipt was absent. [Parent hash verification](parent-artifacts.json)

| Contract | Original objects run | Identical artifact files |
| --- | ---: | ---: |
| v1 | 16 | 34 |
| v2 | 6 | 14 |
| v3 | 16 | 50 |
| v4 | 22 | 68 |

## Canonical encoder

The maintained 164,243-byte source has SHA-256 `55cb2e698afb73da536164504b991dd514be855c9f4da9c3aadd046a55e1dba4`. Source and decoded canonical inspections agree. The inventory contains 45,109 reachable blocks, 25,172 reachable values, 484 reachable loops and 456 nested loops. All four structure counts match the parent. [Encoder inventory](encoder-admission-inventory.json)

| Builder | Width in bytes | Occurrences | Eligible layout and yield |
| --- | ---: | ---: | --- |
| Matrix U8 | 1 | 20 | Yes |
| Matrix U16 | 2 | 1 | Yes |
| Matrix U32 | 4 | 71 | Yes |
| Matrix U64 | 8 | 29 | Yes |
| MatrixPreserveShape U16 | 2 | 4 | Excluded |

The 125 occurrences yielded 125 local cursor certificates, 108 resolved entry extents, 121 eligible layout and yield pairs, and 107 unresolved composition obligations. Repeated activations and whole-entry ownership still need proof before selected code and resource assessment. Whole-entry admission returned the following refusal.

    canonical native compilation: InvalidPlan { node: Some(NodeId(0)), reason: "checked byte collection excludes additional or nested loops" }

Observed native-plan lowering took 0.177 s from source and 0.170 s from decoded bytecode under 256 MiB definition-table permission. Peak RSS was 2,687,320,064 bytes (2.50 GiB) for the serialized destination test binary. This scope includes both encoder forms and the retained and freshly emitted v3 witnesses. [Measured command and output](checks/destinations.log)

## Check results

The ten Rust selections passed 90 tests in total. The runtime-only feature check and four repository checks passed.

| Selection | Tests passed | Exit | Raw evidence |
| --- | ---: | ---: | --- |
| typed | 2 | 0 | [command](checks/typed.command) · [log](checks/typed.log) |
| collections | 2 | 0 | [command](checks/collections.command) · [log](checks/collections.log) |
| destinations | 5 | 0 | [command](checks/destinations.command) · [log](checks/destinations.log) |
| iteration | 3 | 0 | [command](checks/iteration.command) · [log](checks/iteration.log) |
| finite | 1 | 0 | [command](checks/finite.command) · [log](checks/finite.log) |
| bounded-memory | 1 | 0 | [command](checks/bounded-memory.command) · [log](checks/bounded-memory.log) |
| checked-entry | 17 | 0 | [command](checks/checked-entry.command) · [log](checks/checked-entry.log) |
| collection-progress | 1 | 0 | [command](checks/collection-progress.command) · [log](checks/collection-progress.log) |
| invocation | 18 | 0 | [command](checks/invocation.command) · [log](checks/invocation.log) |
| runtime | 40 | 0 | [command](checks/runtime.command) · [log](checks/runtime.log) |
| runtime-only | — | 0 | [command](checks/runtime-only.command) · [log](checks/runtime-only.log) |
| diff | — | 0 | [command](checks/diff.command) · [log](checks/diff.log) |
| codegen | — | 0 | [command](checks/codegen.command) · [log](checks/codegen.log) |
| layout | — | 0 | [command](checks/layout.command) · [log](checks/layout.log) |
| unsafe | — | 0 | [command](checks/unsafe.command) · [log](checks/unsafe.log) |
| missing-finite | Expected refusal | 101 | [command](checks/missing-finite.command) · [log](checks/missing-finite.log) |
| missing-iteration | Expected refusal | 101 | [command](checks/missing-iteration.command) · [log](checks/missing-iteration.log) |
| missing-destinations | Expected refusal | 101 | [command](checks/missing-destinations.command) · [log](checks/missing-destinations.log) |
| missing-collections | Expected refusal | 101 | [command](checks/missing-collections.command) · [log](checks/missing-collections.log) |
