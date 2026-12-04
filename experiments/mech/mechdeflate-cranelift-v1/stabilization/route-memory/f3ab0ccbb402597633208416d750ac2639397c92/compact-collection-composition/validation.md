# Checked collection composition on Apple M1

Tested compiler `f3ab0ccbb402597633208416d750ac2639397c92` at tree `daed4ff81dfe61a134273ea30020b1f560cfa051`, directly above #1017. Apple M1, arm64, macOS 15.6.1, nightly-2026-03-03. Release checks used locked offline dependencies, one build job, and serialized observers. [Receipts](receipts.json) · [Host](host.json)

The focused Rust selections passed 98 tests. The runtime-only feature check and four repository checks passed. The five import hooks refused before linking without the parent receipt.

## Linked composition

Each of the eight programs ran from source and decoded bytecode. Each form completed 32 normal cases, five native failure and recovery cases, the skipped invalid child range, and two overflowing requirements checks. Both forms emitted identical objects and contracts. The linked host contained the runtime-only library and zero parser or Cranelift crates. The checks independently accounted for repeated visits, temporary capacity, retained output and physical release. [Linked output](checks/composition.log)

The later child-growth failure used 64 bytes of payload headroom plus 48 bytes for the simultaneous owner's fallback descriptor. It physically allocated and freed 1,264 bytes. Both the first child and the second child's initial backing fit before growth was denied. [Per-call observations](receipts.json)

| Program | F | P | Builder widths in bytes | Prefix copies per builder | Exported builder |
| --- | ---: | ---: | --- | --- | ---: |
| filtered_children | 5958 | 8192 | 8, 8 | 1, 1 | 0 |
| flat2 | 3287 | 7168 | 1 | 1 | 0 |
| flat3 | 3866 | 11776 | 4 | 1 | 0 |
| mixed_ranges | 2273 | 11776 | 2 | 1 | 0 |
| nested2 | 5994 | 8192 | 8, 2 | 1, 1 | 0 |
| nested3 | 8662 | 14336 | 8, 8, 8 | 1, 1, 1 | 0 |
| sequential3 | 7092 | 9728 | 2, 2, 2 | 1, 1, 1 | 2 |
| sibling_children | 7617 | 12800 | 8, 8, 8 | 1, 1, 1 | 0 |

## Compatibility

The original objects were linked and executed before candidate re-emission. All 258 historical artifact files match the frozen parent receipt. [Parent verification](parent-artifacts.json)

| Version | Original objects run | Identical artifact files |
| --- | ---: | ---: |
| v1 | 16 | 34 |
| v2 | 6 | 14 |
| v3 | 16 | 50 |
| v4 | 22 | 68 |
| v5 | 30 | 92 |

## Canonical encoder

The evidence branch first restored the parent inventory's missing summary, measurement scope, peak RSS and tested revision fields. [Parent metadata correction](https://github.com/mech-lang/benchmarks/commit/cc114b5b24660e8bd562a13ee5c2277b94005820)

The unchanged maintained source has 45,109 reachable blocks, 25,172 reachable values, 484 reachable loops and 456 nested loops. The inventory reports 121 eligible ordinary layouts, 125 local cursor certificates, and 108 resolved entry extents. Of those occurrences, 107 still require enclosing Tail progress and composition. [Inventory](encoder-admission-inventory.json)

Whole-entry refusal is `canonical native compilation: InvalidPlan { node: None, reason: "checked collection composition excludes enclosing Tail and other iteration loops" }`.

Observed native-plan lowering took 0.160 s from source and 0.161 s from decoded bytecode. Peak RSS was 3,113,304,064 bytes. Measurement scope is macOS /usr/bin/time -l around the complete serialized destination test binary, including retained and fresh v3 witnesses. [Observed command and logs](checks/destinations.log)

## Checks

The original invocation run exposed a malformed-record fixture that substituted a valid public U64 endpoint. The test-only revision `9765629edbba0b0e8b6c434d66c70c7459e9c004` corrects that fixture and exercises v6 overflows, malformed selected layout facts, and ambiguous row provenance. The invocation selection passed at that revision. The native implementation and linked artifacts are the tested compiler identified above.

| Selection | Tests passed | Exit | Raw evidence |
| --- | ---: | ---: | --- |
| composition | 3 | 0 | [command](checks/composition.command) · [log](checks/composition.log) |
| typed | 2 | 0 | [command](checks/typed.command) · [log](checks/typed.log) |
| collections | 2 | 0 | [command](checks/collections.command) · [log](checks/collections.log) |
| destinations | 5 | 0 | [command](checks/destinations.command) · [log](checks/destinations.log) |
| iteration | 3 | 0 | [command](checks/iteration.command) · [log](checks/iteration.log) |
| finite | 1 | 0 | [command](checks/finite.command) · [log](checks/finite.log) |
| bounded-memory | 1 | 0 | [command](checks/bounded-memory.command) · [log](checks/bounded-memory.log) |
| checked-entry | 19 | 0 | [command](checks/checked-entry.command) · [log](checks/checked-entry.log) |
| collection-progress | 1 | 0 | [command](checks/collection-progress.command) · [log](checks/collection-progress.log) |
| invocation | 19 passed, one fixture failed | 101 | [command](checks/invocation.command) · [log](checks/invocation.log) |
| runtime | 40 | 0 | [command](checks/runtime.command) · [log](checks/runtime.log) |
| runtime-only | — | 0 | [command](checks/runtime-only.command) · [log](checks/runtime-only.log) |
| diff | — | 0 | [command](checks/diff.command) · [log](checks/diff.log) |
| codegen | — | 0 | [command](checks/codegen.command) · [log](checks/codegen.log) |
| layout | — | 0 | [command](checks/layout.command) · [log](checks/layout.log) |
| unsafe | — | 0 | [command](checks/unsafe.command) · [log](checks/unsafe.log) |
| missing-typed | Expected refusal | 101 | [command](checks/missing-typed.command) · [log](checks/missing-typed.log) |
| missing-finite | Expected refusal | 101 | [command](checks/missing-finite.command) · [log](checks/missing-finite.log) |
| missing-iteration | Expected refusal | 101 | [command](checks/missing-iteration.command) · [log](checks/missing-iteration.log) |
| missing-destinations | Expected refusal | 101 | [command](checks/missing-destinations.command) · [log](checks/missing-destinations.log) |
| missing-collections | Expected refusal | 101 | [command](checks/missing-collections.command) · [log](checks/missing-collections.log) |
| invocation (test-only revision) | 21 | 0 | [command](../../9765629edbba0b0e8b6c434d66c70c7459e9c004/compact-collection-composition/checks/invocation.command) · [log](../../9765629edbba0b0e8b6c434d66c70c7459e9c004/compact-collection-composition/checks/invocation.log) |
| builder-context (test-only revision) | 1 | 0 | [command](../../9765629edbba0b0e8b6c434d66c70c7459e9c004/compact-collection-composition/checks/builder-context.command) · [log](../../9765629edbba0b0e8b6c434d66c70c7459e9c004/compact-collection-composition/checks/builder-context.log) |
| composition-refusals (test-only revision) | 1 | 0 | [command](../../9765629edbba0b0e8b6c434d66c70c7459e9c004/compact-collection-composition/checks/composition-refusals.command) · [log](../../9765629edbba0b0e8b6c434d66c70c7459e9c004/compact-collection-composition/checks/composition-refusals.log) |
| diff (test-only revision) | — | 0 | [command](../../9765629edbba0b0e8b6c434d66c70c7459e9c004/compact-collection-composition/checks/diff.command) · [log](../../9765629edbba0b0e8b6c434d66c70c7459e9c004/compact-collection-composition/checks/diff.log) |
| layout (test-only revision) | — | 0 | [command](../../9765629edbba0b0e8b6c434d66c70c7459e9c004/compact-collection-composition/checks/layout.command) · [log](../../9765629edbba0b0e8b6c434d66c70c7459e9c004/compact-collection-composition/checks/layout.log) |
| unsafe (test-only revision) | — | 0 | [command](../../9765629edbba0b0e8b6c434d66c70c7459e9c004/compact-collection-composition/checks/unsafe.command) · [log](../../9765629edbba0b0e8b6c434d66c70c7459e9c004/compact-collection-composition/checks/unsafe.log) |
