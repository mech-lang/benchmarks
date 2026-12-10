# M1 stored-span, precode-width, and publication-packet checkpoint

The standard M1 compiler at `2d800403dd986ed54946e8ee79dcf8814d2b5fd9` has CLI SHA-256 `3a526ac82dd428eb9470f8a523a6ef9e9ec190332da0e6d730f2dd2aa7526010`. All 111 retained and targeted checks pass, and the 12 regenerated v8 artifact identities match their seals. [Receipts](result.json) · [Review requests](compiler-reviews.txt)

The frozen Level 12 source has bounds for 78 of 81 invocation scopes. The newly certified stored writer copies exactly the collected input interval and carries the current output. The precode-width writer uses the current carried code permutation and lengths. Coverage remains 484 of 606 local effects. The next unresolved scope is 71 at source site 7285. [Focused source and decoded results](source-and-decoded) · [Standard capture](capture/level12)

The Level 6 sparse-repeat slice reaches 52 of 214 scopes and 2,452 actions. It proves the actual initialized U32 history row and current repeat interval for three new scopes. The full Level 6 entry still refuses. [Source and decoded screening result](source-and-decoded/level6-sparse-repeat.json.gz) · [Standard capture](capture/level6)

The reduced scan reaches machine selection under its original frozen configuration. The code applies only layout requests whose recorded geometry fits the current input. The selected resource validator finds 35 source headers and 19 retained backedges. The two reduced writers reach root effect checking and refuse a retained store with no source binding. The compiler checks the six selected public output packet destinations before that refusal. [Reduced build captures](capture)

All six encoder builds refuse, so production C11, the two public smokes, and both archive-bound timing campaigns remain open. [Last relocated C11 witness](../production-source-d4047bb/witness/verified.json)
