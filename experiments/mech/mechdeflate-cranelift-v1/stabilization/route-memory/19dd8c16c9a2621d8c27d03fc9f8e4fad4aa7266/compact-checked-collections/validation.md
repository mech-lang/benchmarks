# M1 checked byte comprehension validation

The M1 tested compiler `19dd8c16c9a2621d8c27d03fc9f8e4fad4aa7266`, tree `b8c815ab6578f7a79ff41bc078e885967d2cff79`, with the included #1015 head `53249669d0b12e049f9cb00209c91b242c8a1b4a`. All nine release selections passed 78 tests. The runtime-only build and four repository checks passed. [Artifact and run receipts](receipts.json)

## Checked byte comprehensions

Source and decoded bytecode each executed 76 normal calls through a linked runtime-only host. All 11 objects, contract facts and outputs agreed across forms. The multi-input witnesses used the original and permuted public payload ports. Increasing the auxiliary row from 1 to 4,096 bytes preserved both output and work for otherwise equal inputs.

| Program | Source | First atom | Second atom | F | Cp | Calls per form | Code bytes | Stack bytes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| counted | inclusive range | literal 0 | U64 port 0 | 2201 | 1 | 8 | 944 | 240 |
| exclusive | exclusive range | U64 port 0 | U64 port 1 | 2191 | 1 | 3 | 904 | 224 |
| filter | row at port 0 | — | — | 2724 | 1 | 9 | 996 | 288 |
| inclusive | inclusive range | U64 port 0 | U64 port 1 | 2202 | 1 | 3 | 960 | 224 |
| length_range | inclusive range | literal 0 | length of port 0 | 2758 | 1 | 8 | 1252 | 320 |
| literal_range | inclusive range | literal 3 | literal 5 | 2213 | 1 | 2 | 968 | 240 |
| map | row at port 0 | — | — | 2730 | 1 | 8 | 1000 | 288 |
| multi | row at port 2 | — | — | 4368 | 1 | 13 | 1516 | 368 |
| permuted | row at port 0 | — | — | 4368 | 1 | 13 | 1508 | 368 |
| renamed | row at port 0 | — | — | 2732 | 1 | 1 | 1008 | 288 |
| wildcard | row at port 0 | — | — | 2186 | 1 | 8 | 792 | 256 |

All selected ranges captured a maximum of 144,115,188,075,855,869 visits. The inclusive filtered program with count zero visited once and returned the canonical empty row. Each valid invocation used its exact work and stack requirement under an 8 MiB account. One-unit work and one-byte stack shortfalls refused before allocation or debit. The normal calls preserved their input loans, transferred only the retained result capacity, and released that capacity on drop. The caller backing was changed and dropped before the output comparison.

## Failure and recovery

| Case | Visits for work | Native status | Canonical block | Source node | Work debit | Allocated bytes | Freed bytes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| first-allocation | 1 | 103426 | 11 | 0 | 19368 | 1120 | 1120 |
| later-growth | 5 | 103426 | 11 | 0 | 30344 | 1124 | 1124 |
| late-arithmetic | 3 | 1 | 10 | 0 | 24848 | 1124 | 1124 |
| reversed-exclusive | 0 | 103427 | 5 | 0 | 16111 | 1120 | 1120 |
| empty-exclusive | 0 | 103427 | 5 | 0 | 16111 | 1120 | 1120 |
| inclusive-overflow | 0 | 103427 | 5 | 0 | 16122 | 1120 | 1120 |
| above-captured-maximum | 0 | 103427 | 5 | 0 | 16111 | 1120 | 1120 |

The first allocation denial allocated only heap infrastructure. The later growth denial and the arithmetic failure each allocated four additional bytes before failing. The four invalid ranges prepaid their fixed work and reported native INVALID at PrepareU64Range. All seven failures preserved the earlier publication and charge. Each retry replaced that result using the same meter and memory account, and the account returned to zero when the replacement was dropped.

The valid exclusive range with 144,115,188,075,855,869 visits overflowed the work calculation before entry and preserved the earlier result’s 4-byte charge. Wrong argument count, kind and shape also refused before entry. Source and decoded forms refused every recorded invalid collection for its stated obligation. [Native calls and refusals](checks/collections.log)

## Historical objects

All 98 retained artifact hashes matched the accepted parent receipt. The candidate linked and ran all 38 original objects (16 v1, 6 v2 and 16 v3) before the corresponding re-emissions. It reproduced the objects and their contracts byte for byte. The v1 scalar and read-only calls retained their zero-allocation behavior. The v2 unreserved second-block denial and the v3 stored reservation and post-reservation arithmetic failure still recovered. The diagnostic append object hash also matched the parent. [v1](checks/finite.log) · [v2](checks/iteration.log) · [v3](checks/destinations.log) · [Bounded memory](checks/bounded-memory.log)

All three configured imports refused to link when the parent receipt root was absent. [v1 receipt refusal](checks/missing-parent-record-v1.log) · [v2 receipt refusal](checks/missing-parent-record-v2.log) · [v3 receipt refusal](checks/missing-parent-record-v3.log)

## Canonical full encoder

The exact 164,243-byte encoder entry reached validated canonical inspection at 268,435,456 bytes of table permission on the first attempt. Source and decoded canonical results agreed. Lowering reported 0.159 s for source and 0.157 s for decoded bytecode. macOS reported 3,113,615,360 bytes of peak resident memory for the full serialized destination selection, including historical and re-emitted linked v3 invocations.

| Canonical fact | Parent | Candidate | Change |
| --- | --- | --- | --- |
| reachable blocks | 45,109 | 45,109 | 0 |
| reachable values | 25,172 | 25,172 | 0 |
| reachable loops | 484 | 484 | 0 |
| nested loops | 456 | 456 | 0 |

All four baseline counts match PR #1015. The checked compact entry refused with `canonical native compilation: InvalidPlan { node: Some(NodeId(0)), reason: "checked byte collection excludes additional or nested loops" }`. The parent stopped on an unsupported checked action. This candidate recognizes the collection family and reaches the one-loop admission rule. Tail 0 retains the certified chunk bound 65,535 at public port 0. Collection cursor analysis established local progress for 125 of 125 collection occurrences. Entry extent resolved for 108. The U8 builder predicate applied to 20. Nested composition remains open for 107 collection occurrences, including 90 with a resolved entry extent. [Canonical inventory](encoder-admission-inventory.json)

| Proof layer | Status | Collection occurrences |
| --- | --- | --- |
| body | assessed | 125 |
| composition | not needed for this activation | 18 |
| composition | unresolved | 107 |
| entry extent | established | 108 |
| entry extent | unresolved | 17 |
| local cursor | established | 125 |
| selected code | not assessed | 125 |
| whole entry | not assessed per loop | 125 |
| yield | U8 builder | 20 |
| yield | requires another builder or layout | 105 |

| Unresolved entry extent | Collection occurrences |
| --- | --- |
| checked collection requires a public U8 row or a selected unstepped U64 range | 4 |
| checked range endpoint must trace to a U64 literal, public U64, or public U8 length | 13 |

The body classifier assessed 543 direct collection-body sites. The independent yield and builder check accounts for the wider results. Checked admission of the complete encoder also needs wider layouts and operations, whole-entry ownership, and composed work across its loops. Generated whole-entry helpers and frames require checked emission to reach selection. The inventory records each loop’s actual symbolic source, origin, entry-extent status, and body or builder obligations.

## Reproduction

Set `BENCHMARKS` to the absolute path of the evidence checkout and `RESULTS` to a writable directory. Run from the tested compiler checkout with the pinned nightly and offline dependencies.

```sh
export BENCHMARKS RESULTS
export TESTED_COMPILER_SHA="19dd8c16c9a2621d8c27d03fc9f8e4fad4aa7266"
export MECH_PARENT_RECORD="$BENCHMARKS/experiments/mech/mechdeflate-cranelift-v1/stabilization/route-memory/11837c774edbcb7a59f1b43c5044281200707001/compact-borrowed-destinations"
export MECH_COLLECTION_RECORD="$RESULTS/$TESTED_COMPILER_SHA/compact-checked-collections"
mkdir -p "$MECH_COLLECTION_RECORD"
export MECH_TEST_COMPACT_PARENT_OBJECTS="$MECH_PARENT_RECORD/artifacts/candidate-v1"
export MECH_TEST_COMPACT_PARENT_ITERATION_OBJECTS="$MECH_PARENT_RECORD/artifacts/candidate-v2"
export MECH_TEST_COMPACT_PARENT_DESTINATION_OBJECTS="$MECH_PARENT_RECORD/artifacts/candidate-v3"
export MECH_TEST_COMPACT_EXPORT="$MECH_COLLECTION_RECORD/artifacts/candidate-v1"
export MECH_TEST_COMPACT_ITERATION_EXPORT="$MECH_COLLECTION_RECORD/artifacts/candidate-v2"
export MECH_TEST_COMPACT_DESTINATIONS_EXPORT="$MECH_COLLECTION_RECORD/artifacts/candidate-v3"
export MECH_TEST_COMPACT_COLLECTIONS_EXPORT="$MECH_COLLECTION_RECORD/artifacts/candidate-v4"
export MECH_TEST_COMPACT_INVENTORY="$MECH_COLLECTION_RECORD/encoder-admission-inventory.json"
export CARGO_BUILD_JOBS=1
unset MECH_INLINE_OWNER_RECORDS
set -e

gpu_tests() {
    cargo +nightly-2026-03-03 test --release --locked --offline -p mech-gpu --no-default-features --features canonical-native-program "$@"
}

gpu_tests --test canonical_artifact_program compact_checked_collections -- --test-threads=1 --nocapture
(
    export CARGO_TARGET_AARCH64_APPLE_DARWIN_RUNNER="/usr/bin/time -l"
    gpu_tests --test canonical_artifact_program compact_checked_destinations -- --test-threads=1 --nocapture
)
for filter in compact_checked_iteration compact_checked_invocation compact_bounded_memory; do
    gpu_tests --test canonical_artifact_program "$filter" -- --test-threads=1 --nocapture
done
for filter in checked_entry collection_progress compact_invocation native_artifact::compact_runtime; do
    gpu_tests --lib "$filter" -- --test-threads=1
done
cargo +nightly-2026-03-03 check --locked --offline -p mech-gpu --no-default-features --features canonical-native-program-runtime --lib
git diff --check 53249669d0b12e049f9cb00209c91b242c8a1b4a HEAD
python3 -B scripts/check-native-codegen-contract.py
python3 -B scripts/check-rust-module-layout.py
bash scripts/check-unsafe-boundaries.sh
```

The [raw checks](checks) include each command and exit status, including the three expected receipt refusals. A zero in a check without Rust tests is its process exit status.

| Selection | Result | Log |
| --- | --- | --- |
| bounded-memory | 1 | [bounded-memory](checks/bounded-memory.log) |
| checked-entry | 15 | [checked-entry](checks/checked-entry.log) |
| codegen | 0 | [codegen](checks/codegen.log) |
| collection-progress | 1 | [collection-progress](checks/collection-progress.log) |
| collections | 2 | [collections](checks/collections.log) |
| destinations | 5 | [destinations](checks/destinations.log) |
| diff | 0 | [diff](checks/diff.log) |
| finite | 1 | [finite](checks/finite.log) |
| invocation | 13 | [invocation](checks/invocation.log) |
| iteration | 3 | [iteration](checks/iteration.log) |
| layout | 0 | [layout](checks/layout.log) |
| runtime | 37 | [runtime](checks/runtime.log) |
| runtime-only | 0 | [runtime-only](checks/runtime-only.log) |
| unsafe | 0 | [unsafe](checks/unsafe.log) |
