# Checked collection follow-up on Apple M1

Tested compiler `d2a2d39741ee2ce98a9416c859305e7b7b463746` at tree `b433710099811d5f2bc009f389cbc35066be04ce` on [Mech PR #1018](https://github.com/mech-lang/mech/pull/1018). The checks used locked offline dependencies and a single release build job. The initial build was interrupted during dependency compilation. The completed run reused its compiled dependencies. [Environment](environment.txt)

## Linked composition

All eight witnesses linked and ran from both source and decoded bytecode. The two forms produced identical object bytes, bytecode and contract facts. Each form ran 32 regular invocations, five failure and recovery cases, one skipped invalid range and two overflowing requirements cases. The linked host used the runtime-only feature and contained zero parser or Cranelift crates. [Composition command](checks/composition.command) · [Composition log](checks/composition.log)

| Allocation denied at | Failed allocation and release, each in bytes | Retry work debit | Retained retry bytes |
| --- | ---: | ---: | ---: |
| First child allocation | 1,120 | 40,154 | 32 |
| Outer growth | 1,152 | 58,556 | 64 |
| Later child growth | 1,264 | 101,022 | 32 |

Each denied call preserved the prior 64-byte result, and retrying the same inputs after the pressure reservation was released produced the expected row. The driver checked work debits, backing allocation and release, the retained result, and the final empty account. Arithmetic and invalid-range errors recovered with corrected inputs. The source and decoded runs produced the same observations.

The previous compatibility record remains available at its original revision. [Original validation](../../f3ab0ccbb402597633208416d750ac2639397c92/compact-collection-composition/validation.md)

## Proof and encoder inventory

The selected-code regression accepted a certified loop calling a clean acyclic helper and refused the same graph when that helper carried a duplicate header or latch marker. The ownership regression called the private scope check with a child descriptor used after Finish, a descriptor escaping the parent region, and a use with a path that bypasses Finish. [Proof log](checks/checked-entry.log)

The encoder inventory confirmed 107 collection occurrences under six enclosing Tail loops. The counts by parent ID are 26 (1), 34 (1), 55 (84), 59 (1), 67 (1), and 202 (19). The inventory now describes the collection forest, scoped ownership, and one owned entry-level publication. [Inventory](encoder-admission-inventory.json)

| Selection | Passed | Exit code | Command and log |
| --- | ---: | ---: | --- |
| Checked-entry proofs | 21 | 0 | [Command](checks/checked-entry.command) · [Log](checks/checked-entry.log) |
| Linked and source/decoded composition | 3 | 0 | [Command](checks/composition.command) · [Log](checks/composition.log) |
| Encoder admission inventory | 1 | 0 | [Command](checks/inventory.command) · [Log](checks/inventory.log) |
