# M1 production admission checkpoint

Compiler commit `6f8367160d241ba0f0497d915574ca61422983e0` was built through the standard Apple AArch64 CLI. [Compiler executable identity](compiler.sha256) and the [build result](result.json) bind the replay to that executable. The [preceding row-concatenation receipt](../production-v9-row-join-772b4fb) covers the real v9 witness archive and its relocated C11 call.

| Entry | Source coverage | Standard CLI result |
| --- | --- | --- |
| Reduced scan | 35 scopes and 288 effects | Saved layout rejects the fallthrough at the configured code boundary |
| Reduced literal and stored arms | 10 scopes and 740 reachable actions | Selected backedge does not reach its certified header |
| Standalone reduced stored writer | Local stored-block proof | Whole-entry prefix and publication obligations remain |
| Frozen Level 6 | Literal, match and standalone output-publication lemmas | Selected copying and publication remain at the literal terminal |
| Frozen Level 12 | 37 of 81 invocation bounds and 456 of 606 effects | Scope 29, header 2821, lacks the bound needed for whole-entry admission |
| Combined archive | The individual builds refused | Package command exits 1 |

The [capture files](capture) retain all six exit statuses and raw diagnostics. The scan uses the frozen Level 12 configuration. The stored and literal reducers use the published entry-composition configuration. A separate probe with the full Level 12 configuration on the reduced writer hit its vector-route requirements before selection. The table records the published reduced-entry recipe, which reaches actual selected code.

All 102 [regression checks](regressions) passed, including the phase-dependent cost regression and linked C11 checks. The [fresh v8 map](v8-object-files.json) matches all 12 sealed values. The three [tamper checks](v8-tamper.log) reject the wrong read, an extra read, and matching incorrect digests. [Literal terminal replay](literal-terminal-proof.json) records two positives and five mutations in both source and decoded forms.

The [scan selector replay](scan-source-replay) isolates the selector and ownership lemmas. Its extracted planner leaves two sampler actions to the full compiler. The standard CLI receipt includes both. The [writer source replay](writer-source-replay) records the branch joins and the reduced literal traversal independently of machine-code admission.

Build the compiler with the [baseline regression harness](../header-resource-slice-a9e83d2/regression-harness/run-regressions.py). Keep the artifact catalog from the standard build. It is the source of the compiler and dependency identities for the regressions. The checked-entry suite includes the actual selected work module and the retained phase-cost cases.

```sh
bash replay-reduced.sh "$MECH_CHECKOUT" "$CLI" "$RUN/scan" scan
bash replay-reduced.sh "$MECH_CHECKOUT" "$CLI" "$RUN/literal" literal
bash replay-reduced.sh "$MECH_CHECKOUT" "$CLI" "$RUN/stored" stored
```

The reduced replay stops on a failed standard build. For a successful build it checks the relocated archive bytes and selected v9 report before linking the outside consumer. Both consumer sources pass C11 syntax checks against the generated header templates. All reduced and production archive-linked tests, public smokes, and timing campaigns remain open at this checkpoint.
