# Checked bounded iteration on Apple M1

The tested compiler is [`e9238651acb3`](https://github.com/mech-lang/mech/commit/e9238651acb39819f7c8a598bab86e39fafb57cb), tree `e1e61c328d6415f833e4a2a748f947b85aff3da6`. This run used the original objects exported by the previous M1 run at [`8e1ab45266de`](https://github.com/mech-lang/mech/commit/8e1ab45266de55b5aff869bc40133595cba55d39) using the retained test-only export patch. Its SHA-256 is `08b56577c7370d12a04927dadb213e4323d8b12a8612da76257d733d64351e34`. This evidence extends benchmark revision `1fdddfba54103a5cb4204efd0c1440c1b3260780`.

The machine-readable receipts contain per-call work, memory, hashes, selected functions and exact commands. The encoder inventory records the compiler refusal and the scope of each count. The retained files contain genuine parent objects and the three candidate witnesses. The separate pre-validation observation applies a read-only [test patch](fixed-limit-observation.patch) to the tested tree, runs the [fixed-limit command](checks/fixed-limit-observation.command) and reduces its four matching snapshots with the [census script](prevalidation-inventory.py). [Receipts](receipts.json) · [Encoder inventory](encoder-admission-inventory.json) · [Artifacts](artifacts)

The formatting commit reproduced the pinned formatter’s output on four files. The final commit stages generated origin constants in the two temporary linked-host programs. Its changes are confined to five test-support files. All six candidate suites and the runtime-only build ran on this commit. The separate encoder observation used a checkout of the same commit with the read-only diagnostic patch. The parent-export log is retained from the earlier export. The parent hash check and execution of those objects ran again. [Formatter comparison](checks/format-source.log) · [Previous M1 evidence](https://github.com/mech-lang/benchmarks/blob/d4ff8d08e655bab3c475da626446fa1886333065/experiments/mech/mechdeflate-cranelift-v1/stabilization/route-memory/68d0587c9f1ddea917434184f8b328cc084f8fc4/compact-bounded-iteration/validation.md)

| Local check | Result |
| --- | --- |
| [bounded-memory](checks/bounded-memory.log) | 1 passed |
| [checked-entry](checks/checked-entry.log) | 13 passed |
| [codegen](checks/codegen.log) | Passed |
| [compact-invocation](checks/compact-invocation.log) | 6 passed |
| [compact-runtime](checks/compact-runtime.log) | 37 passed |
| [diff](checks/diff.log) | Passed |
| [fixed-limit-observation](checks/fixed-limit-observation.log) | 1 passed |
| [format-source](checks/format-source.log) | Passed |
| [iteration](checks/iteration.log) | 6 passed |
| [layout](checks/layout.log) | Passed |
| [parent-export](checks/parent-export.log) | 1 passed |
| [runtime-only](checks/runtime-only.log) | Passed |
| [static-architecture](checks/static-architecture.log) | Passed |
| [unsafe](checks/unsafe.log) | Passed |
| [v1](checks/v1.log) | 1 passed |

## Reproduce on another checkout

Set `MECH_EVIDENCE` to this evidence directory and `MECH_RUN` to a new empty scratch directory. The commands below run from the indicated compiler checkout. The checks table links the original M1 commands and output.

At the tested compiler commit, run the bounded-iteration suite to emit and execute both artifact forms and export the v2 objects.

```sh
MECH_TEST_COMPACT_ITERATION_EXPORT="$MECH_RUN/candidate-v2" MECH_TEST_COMPACT_INVENTORY="$MECH_RUN/encoder.json" CARGO_BUILD_JOBS=1 cargo +nightly-2026-03-03 test --release --locked --offline -p mech-gpu --no-default-features --features canonical-native-program --test canonical_artifact_program compact_checked_iteration -- --test-threads=1 --nocapture
```

At the same commit, the linked compatibility driver imports the archived parent objects and compares them with freshly emitted objects.

```sh
MECH_TEST_COMPACT_PARENT_OBJECTS="$MECH_EVIDENCE/artifacts/parent-v1" CARGO_BUILD_JOBS=1 cargo +nightly-2026-03-03 test --release --locked --offline -p mech-gpu --no-default-features --features canonical-native-program --test canonical_artifact_program compact_checked_invocation -- --test-threads=1 --nocapture
```

To reconstruct the originals, apply `parent-export.patch` in a disposable checkout of the pinned compiler parent and run that same test with `MECH_TEST_COMPACT_EXPORT="$MECH_RUN/parent-v1"`. The parent check records the exact emission command and the expected object and bytecode hashes. [Parent command](checks/parent-export.command) · [Hashes](checks/parent-hashes.json)

To repeat the read-only encoder census, use a separate disposable checkout of the tested compiler commit. The observer writes one line per graph observation and a matching layout-classification file. The reducer checks agreement before writing the counts.

```sh
git apply "$MECH_EVIDENCE/fixed-limit-observation.patch"
MECH_TEST_COMPACT_PREVALIDATION_SNAPSHOT="$MECH_RUN/encoder.ndjson" CARGO_BUILD_JOBS=1 cargo +nightly-2026-03-03 test --release --locked --offline -p mech-gpu --no-default-features --features canonical-native-program --test canonical_artifact_program full_encoder_admission_inventory -- --test-threads=1 --nocapture
python3 "$MECH_EVIDENCE/prevalidation-inventory.py" "$MECH_RUN/encoder.ndjson" "$MECH_RUN/encoder-census.json"
```

## Linked M1 witnesses

The implementation tested on the M1 is `e9238651acb39819f7c8a598bab86e39fafb57cb`, tree `e1e61c328d6415f833e4a2a748f947b85aff3da6`. Source and decoded bytecode emitted identical objects and resource records. Both artifact forms ran in an independently linked runtime-only host. The stored writer used the four maintained components with the 28,305-byte entry assembly.

| Program | K | G | F | Prefix sites | Span sites | Generated bytes | Generated stack bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stored writer | 65,535 | 6 | 6,724 | 4 | 1 | 2,728 | 336 |
| Seven-byte framing | 7 | 2 | 4,448 | 2 | 1 | 1,752 | 320 |
| Zero-header copy | 7 | 0 | 4,437 | 2 | 1 | 1,736 | 320 |

| Stored input bytes | Traversals | Output bytes | Work charged | Allocation attempts | Retained capacity bytes |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 1 | 5 | 27,448 | 3 | 64 |
| 1 | 1 | 6 | 27,468 | 3 | 64 |
| 65,535 | 1 | 65,540 | 1,338,148 | 5 | 65,540 |
| 65,536 | 2 | 65,546 | 2,000,438 | 6 | 98,310 |
| 131,071 | 3 | 131,086 | 4,759,928 | 8 | 147,465 |
| 1,769,446 | 28 | 1,769,586 | 414,560,378 | 14 | 2,359,440 |

The 28-block call allocated 4,736,641 bytes physically, freed 2,377,201 before returning and freed the remaining 2,359,440 on output drop. All stored streams inflated to the original bytes. The seven-byte controls covered partial and exact chunks and a canonical-empty output.

Under account pressure, the 65,535-byte control retained a 65,540-byte backing. The 65,536-byte call failed at source site 44 with native status `0x19402`. It allocated and freed 66,772 physical bytes, preserved the prior output and debited 2,000,438 work units once. The account used 8,256,416 bytes immediately before the call and returned to that balance on failure. Releasing pressure allowed the same program, meter and account to produce 65,546 bytes. All accounts ended at zero.

The eight format-1 objects rebuilt at the pinned parent matched the recorded hashes in both artifact forms. The candidate runtime linked and executed both sets of original objects before the candidate compiler re-emitted them. Every replacement object and v1 contract was byte-identical. The scalar and read-only cases recorded zero allocation attempts. The legacy append diagnostic reproduced its pinned object hash.

## Full-encoder admission

The fixed-limit checked call stopped during `current visits before lowering`. Current-visit validation budgets a dense bitset row for each candidate block. Its 46,260 rows at 3,328 bytes required 153,953,280 bytes against the 67,108,864-byte allowance. Original and decoded artifacts agreed on one root node, two public inputs, 5,567 lexical blocks, 16,966 declared operation sites in 38 families and 367 lexical recursion sites. Canonical reachability can remove or combine these declarations.

A read-only probe captured the candidate at that same fixed-limit refusal. The candidate had 46,260 blocks, of which 45,109 were reachable in its declared graph. There were 484 reachable loop declarations, 456 nested declarations and 31 cyclic strongly connected components. All four graph observations and both schema classifications matched byte for byte. These counts describe the stage before canonical rewrites and successful current-visit validation. The inventory includes each loop’s carrier, declared edge, nesting, source origin and outstanding validation obligation. Collection-source reads use the declaring iteration ID. These graph and schema observations also matched the preceding M1 run.

| Area | Established here | Full-encoder obligation at the fixed limits |
| --- | --- | --- |
| Layout and structural action | Scalar and U8 lanes in acyclic tuples and records | The artifact declares 24 enum packs and 553 indexed assignments. The candidate contains 16 reachable layout families and 66 action families. The existing checked-layout predicate rejects 5,904 candidate values across 8 families. Final recipes require current-visit validation. |
| Loop bound | One unnested post-update clipped Tail | The pre-validation candidate has 484 loop declarations. Of these, 474 have a different loop kind or occur inside another loop. Establishing final per-loop progress requires canonical validation. |
| Ownership transition | One public loan, a zero-capacity seed and one growing owned accumulator | The full entry declares two inputs. Its 7 reachable candidate sequence families include 4 clear sites and 2 reserve sites. Its two-loan ownership transitions still require proof. |
| Work and resources | Fixed six-word policy for the certified byte loop | Composing bounds for the encoder depends on source progress and accumulator extents. |
| Generated helpers and call edges | One selected loop, acyclic calls, typed prefix and span copies | The fixed-limit refusal occurred before function selection. Retained helper bodies, copies and frame depths remain unassessed. |

One measured compiler limit blocks canonical inspection. Each of the five proof areas above has an outstanding dependency. The candidate’s operation and layout family counts appear in the inventory. Counts of obligations surviving the final canonical rewrites remain unavailable at the fixed limits.

The unsupported candidate values comprised 2,529 tuples with unsupported members, 2,090 U32 matrices, 709 U64 matrices, 328 records with unsupported fields, 121 U16 matrices, 81 ID values, 40 enum values, and 6 matrices of records. The per-family representatives include a source origin in the inventory.
