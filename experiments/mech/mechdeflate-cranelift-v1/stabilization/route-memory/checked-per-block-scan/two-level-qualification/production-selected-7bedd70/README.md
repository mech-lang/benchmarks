# M1 production selection checkpoint

The standard M1 release build at `7bedd70e3b50515e9305aede4fdbc45a15e3466a` produced CLI SHA-256 `1f37c6602379c9090065f8db997d4c275a41b1b8d6669875abb45297b22a8b8c`. The [build results](result.json) record six exit statuses and the original [compiler logs](capture). All six builds refused before package emission.

| Entry | Source coverage | Last result |
|---|---|---|
| Reduced scan | 35 scopes, 288 effects | Saved AArch64 block start 4052 is absent from the emitted code. The literal pool starts at 5120 bytes versus 5112 in the saved profile. |
| Reduced literal and stored | 10 scopes, 740 reachable actions | A generated cycle lacks a certified header or backedge. |
| Reduced standalone stored | 8 scopes, 356 reachable actions | A generated cycle lacks a certified header or backedge. |
| Frozen Level 6 | Stored, literal and match output bounds and final flush are joined | Whole-entry selected copy and publication accounting remains open. |
| Frozen Level 12 | 71 of 81 invocation bounds, 472 of 606 local effects | Scope 31 at header 3009 is the first uncovered scope. |
| Combined library | Stops at frozen Level 12 | Exit 1, before archive emission. |

The preceding selection logs show the two writer latches reaching the numeric dispatcher. Moving the original source loop marker to that entry resolves that recorded mismatch. The new refusal leaves another generated cycle to bind. [Preceding selection logs](preceding-selection)

The stored writer's source and independently decoded replays agree on its current returned row, bounds for the clipped payload and prefix, and seven targeted negative cases. The packed-pass replays agree on at most 13 visits per activation, exact carried row identities, and 13 targeted negatives. [Source and decoded records](source-and-decoded)

Use `replay-reduced.sh` from the preceding checkpoint with the standard CLI and a fresh results root for each reduced source. The scan uses the frozen Level 12 configuration. Both writers use `../entry-composition/compiler.mcfg` relative to the qualification recipe, as recorded in the original reduced-entry recipe. Use `../replay-frontiers.sh` with `capture` for the individual frozen and combined build statuses. [Preceding checkpoint](../production-admission-6f83671)

All 105 regression checks passed. The new tests cover the retained header, copy operands clipped against the same row, and the empty backing helper's layout. The fresh map matches every one of the 12 sealed v8 artifact identities. The verifier mutations still refuse incorrect reads and digests. [Regression checks](regressions), [fresh v8 map](observed-v8.json), [verifier mutations](v8-tamper.log)

The previous row-join witness remains the last archive linked and called from C11. Production C11, both public smokes, and both timing campaigns await the frozen combined package. [Row-join witness](../production-v9-row-join-772b4fb)
