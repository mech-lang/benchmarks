# M1 checked byte-destination validation

Tested compiler `11837c774edbcb7a59f1b43c5044281200707001`, tree `59b24265bce441bdb64b83a7fc303d2302c39034`, pinned implementation starting point `5e5fe1d78f5b7a99e3dd98b72140e3e16c4994da`. The child includes #1013 at `e9238651acb39819f7c8a598bab86e39fafb57cb`. The evidence branch starts at `d4ff8d08e655bab3c475da626446fa1886333065`. Native execution used an Apple M1, macOS 15.6.1 and nightly-2026-03-03. The seven release selections passed 68 tests. Machine and artifact identities are in [receipts.json](receipts.json).

## Generic byte construction

Each artifact form executed 69 scheduled calls. The framing, zero-header and source-reordered entries covered empty, partial, exact and multiple chunks. The epilogue appended its final byte on each branch. The four-input programs exercised both marker values and all three auxiliary lengths. For the same marker, payload and prefix, the one-byte and 4,096-byte auxiliary rows gave identical output hashes and work requirements. Every scheduled invocation checked the exact charge and one-unit work and one-byte stack refusals. All 14 invalid programs failed on their specific ownership or progress obligation in both forms. The renamed program independently derived a chunk bound of 11 and three bytes of fixed growth inside the loop and three outside it.

| Program | Payload port | Prefix port | K | B | G | F | Cp | Cs | Code bytes | Stack bytes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| frame | 0 | 1 | 7 | 2 | 2 | 7244 | 5 | 1 | 2756 | 400 |
| plain | 0 | 1 | 7 | 0 | 0 | 7767 | 5 | 1 | 2844 | 368 |
| epilogue | 0 | 1 | 7 | 3 | 2 | 8354 | 6 | 1 | 3208 | 400 |
| multi | 3 | 2 | 7 | 3 | 2 | 9981 | 5 | 1 | 3616 | 448 |
| permuted | 2 | 3 | 7 | 3 | 2 | 9981 | 5 | 1 | 3616 | 448 |
| reordered | 1 | 0 | 7 | 2 | 2 | 7242 | 5 | 1 | 2756 | 400 |
| division | 0 | 1 | 7 | 3 | 2 | 7870 | 5 | 1 | 3320 | 368 |
| stored | 0 | 1 | 65535 | 5 | 6 | 10129 | 7 | 1 | 4228 | 384 |

The unchanged stored entry was checked at six sizes with empty and three-byte prefixes. At eight bytes it also ran with separate loans, a prefix sliced from the payload and a prefix covering the entire payload. The tests compared the prefix and stored stream against an independent writer, inflated the suffix, compared the established golden cases, changed and dropped loan backing, and then read the owned result. For 1,769,446 input bytes and a 3-byte prefix the charge was 722,575,223 work units. The invocation allocated 1,770,709 bytes, freed 1,120 before publication and freed the remaining 1,769,589 on output drop.

## Failure and recovery

| Program | Native status | Canonical block | Source node | Infrastructure bytes | Allocated | Freed | Prepaid work |
| --- | --- | --- | --- | --- | --- | --- | --- |
| stored | 103426 | 7 | 5 | 1120 | 1120 | 1120 | 3190869 |
| division | 1 | 10 | 8 | 1120 | 1133 | 1133 | 38052 |

The original source origins are in the program records. Each native failure preserved the earlier output and its charge, restored the memory account, freed its private allocations and consumed exactly its prepaid work. Retrying with the same program, meter and account succeeded, and dropping the last output released the retained capacity. The earlier unreserved second-block denial also executed against each of the genuine and re-emitted v2 object sets.

## Compatibility

With each import hook enabled separately, omitting the exported receipt directory produced the expected refusal before linking. [v1 refusal](checks/missing-parent-record-v1.log) · [v2 refusal](checks/missing-parent-record-v2.log)

All 48 retained files matched the pinned parent receipts. For each form, the new runtime executed eight original v1 and three original v2 objects before candidate emission. Each re-emitted object, including its embedded contract, matched its genuine counterpart. The scalar and read-only witnesses kept their zero-allocation checks. All eight v3 objects matched between source and decoded forms. Per-object contract, bytecode, native runtime and output hashes are recorded in [receipts.json](receipts.json).

## Complete encoder

The exact 164,243-byte full entry reached canonical inspection. Source and decoded bytecode agreed on 45,109 reachable blocks of 46,260, 25,172 reachable values of 25,602, 2,745 reachable strongly connected components of 3,896, and 31 cyclic reachable components. The plan had 484 reachable loops, 456 of them nested. Both forms completed lowering with 268,435,456 bytes of definition-table permission on the first attempt. The reported native lowering stage took 0.180 s for source and 0.176 s for decoded input. The complete serialized destination test command reached a maximum resident size of 2,273,673,216 bytes as reported by macOS. This measurement covers canonical inspection and the linked host work.

The checked entry returned `canonical native compilation: InvalidPlan { node: Some(NodeId(0)), reason: "unsupported checked compact action" }`. Global layout derivation succeeded, so the checked recipe classifier assessed individual operations. Tail 0 has a certified public payload at port 0 with a chunk bound of 65,535. The remaining 483 loops require further proof. The full record contains the representative schema and origin for each value family, each loop’s carrier, source origin, backedge and outstanding proof, plus operation counts for the total and reachable graph. [Canonical inventory](encoder-admission-inventory.json)

| Loop kind | Result of existing proof | Reachable loops |
| --- | --- | --- |
| Collection | counted or collection iteration requires another bound | 125 |
| Tail | bounded iteration excludes nested Tail loops | 89 |
| Tail | bounded iteration requires a certified payload span | 262 |
| Tail | numeric phase contains a non-Tail child | 6 |
| Tail | payload source must be the invariant public input | 1 |
| Tail | public clipped progress established | 1 |

| Reachable value family | Values |
| --- | --- |
| `Bool (supported=true)` | 2405 |
| `Enum (supported=false)` | 40 |
| `Id (supported=false)` | 81 |
| `Index (supported=true)` | 2 |
| `Matrix<Record> (supported=false)` | 6 |
| `Matrix<U16> (supported=false)` | 121 |
| `Matrix<U32> (supported=false)` | 2090 |
| `Matrix<U64> (supported=false)` | 588 |
| `Matrix<U8> (supported=true)` | 780 |
| `Record (supported=false)` | 328 |
| `Record (supported=true)` | 93 |
| `SignedInteger(W64) (supported=true)` | 24 |
| `Tuple (supported=false)` | 2529 |
| `Tuple (supported=true)` | 534 |
| `U16 (supported=true)` | 79 |
| `U32 (supported=true)` | 2099 |
| `U64 (supported=true)` | 12317 |
| `U8 (supported=true)` | 1056 |

| Canonical buffer operation | Reachable sites |
| --- | --- |
| MatrixConversion | 3 |
| MatrixHorizontal(1) | 1 |
| MatrixHorizontal(2) | 5 |
| MatrixIndexedReplace | 553 |
| SequenceAppend | 27 |
| SequenceAppendLeBytes | 20 |
| SequenceAppendSublist | 2 |
| SequenceClear | 4 |
| SequenceReserve | 2 |
| SequenceWithCapacity | 7 |

Whole-program destination lineage and a composed work bound require the wider loop and layout proofs. Selected copy multiplicities, helper bodies and native frames require an admitted whole entry.

## Reproduction

Set `BENCHMARKS` to the absolute path of this evidence checkout and `RESULTS` to a writable output directory. The macOS timer records peak resident memory for the complete destination selection. [Original command](checks/destinations.command)

```sh
export MECH_PARENT_RECORD="$BENCHMARKS/experiments/mech/mechdeflate-cranelift-v1/stabilization/route-memory/68d0587c9f1ddea917434184f8b328cc084f8fc4/compact-bounded-iteration"
export MECH_DESTINATION_RECORD="$RESULTS/compact-borrowed-destinations"
mkdir -p "$MECH_DESTINATION_RECORD"
export MECH_TEST_COMPACT_PARENT_OBJECTS="$MECH_PARENT_RECORD/artifacts/parent-v1"
export MECH_TEST_COMPACT_PARENT_ITERATION_OBJECTS="$MECH_PARENT_RECORD/artifacts/candidate-v2"
export MECH_TEST_COMPACT_EXPORT="$MECH_DESTINATION_RECORD/artifacts/candidate-v1"
export MECH_TEST_COMPACT_ITERATION_EXPORT="$MECH_DESTINATION_RECORD/artifacts/candidate-v2"
export MECH_TEST_COMPACT_DESTINATIONS_EXPORT="$MECH_DESTINATION_RECORD/artifacts/candidate-v3"
export MECH_TEST_COMPACT_INVENTORY="$MECH_DESTINATION_RECORD/encoder-admission-inventory.json"
unset MECH_INLINE_OWNER_RECORDS
export CARGO_BUILD_JOBS=1
```

From the tested compiler checkout, use the recorded nightly and its offline dependencies. The original commands, logs and exit statuses are under [checks](checks).

```sh
set -e
gpu_test() {
  cargo +nightly-2026-03-03 test --release --locked --offline -p mech-gpu --no-default-features --features canonical-native-program "$@"
}
(
  export CARGO_TARGET_AARCH64_APPLE_DARWIN_RUNNER="/usr/bin/time -l"
  gpu_test --test canonical_artifact_program compact_checked_destinations -- --test-threads=1 --nocapture
)
for selection in compact_checked_iteration compact_checked_invocation; do
  gpu_test --test canonical_artifact_program "$selection" -- --test-threads=1 --nocapture || exit 1
done
for selection in checked_entry compact_invocation native_artifact::compact_runtime; do
  gpu_test --lib "$selection" -- --test-threads=1 || exit 1
done
gpu_test --test canonical_artifact_program compact_bounded_memory -- --test-threads=1 --nocapture
cargo +nightly-2026-03-03 check --locked --offline -p mech-gpu --no-default-features --features canonical-native-program-runtime --lib
git diff --check 5e5fe1d78f5b7a99e3dd98b72140e3e16c4994da 11837c774edbcb7a59f1b43c5044281200707001
python3 -B scripts/check-native-codegen-contract.py
python3 -B scripts/check-rust-module-layout.py
bash scripts/check-unsafe-boundaries.sh
```

| Local selection | Passed | Raw result |
| --- | --- | --- |
| bounded-memory | 1 | [bounded-memory](checks/bounded-memory.log) |
| checked-entry | 13 | [checked-entry](checks/checked-entry.log) |
| codegen | exit 0 | [codegen](checks/codegen.log) |
| destinations | 5 | [destinations](checks/destinations.log) |
| diff | exit 0 | [diff](checks/diff.log) |
| finite | 1 | [finite](checks/finite.log) |
| invocation | 8 | [invocation](checks/invocation.log) |
| iteration | 3 | [iteration](checks/iteration.log) |
| layout | exit 0 | [layout](checks/layout.log) |
| runtime | 37 | [runtime](checks/runtime.log) |
| runtime-only | exit 0 | [runtime-only](checks/runtime-only.log) |
| unsafe | exit 0 | [unsafe](checks/unsafe.log) |
