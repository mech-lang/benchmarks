# M1 production admission checkpoint

The standard M1 release CLI at 0b21076c1b26fdeb645676ce6bf5c2a9b834ce53 accepted the frozen Level 12 block layout and its matching register profile. Both the individual and combined builds certified 81 loop scopes, 606 source effects, and 1,839 owner-frame transfers. They stopped at selected indexed read 606. The reduced scan certified 35 loop scopes and 288 effects and reached the same indexed read. The reduced literal and stored writers verified selected copying and output retention before refusing an unaccounted reference-count store. The Level 6 focused inventory resolves 94 of 214 scopes and 8,993 of 20,726 local actions. [Exact replay and refusals](result.json)

The frozen saved layout expects one instruction for each authenticated return. The supporting geometry and focused tests record how the Apple AArch64 return encoding restores the saved block heads. The stored-writer diagnostic records the reference-count decrement between successful retention and the final output packet. [Source and decoded verification](source-and-decoded) [Stored-writer diagnostic](stored-after-cleanup.clif.gz)

The two local regression attempts together passed 126 maintained checks and five folded-owner tests against this compiler revision. The first attempt passed the focused and linked suites and ran out of disk while linking the checked-entry tests. The exact retry completed the checked-entry, invocation, folded-owner, and packaging tests after space was recovered. All 12 sealed v8 digest values matched freshly generated artifacts. [Local test records](regressions) [v8 digests](observed-v8.json)

All six encoder build attempts exited 1. The relocated G1 row-join C11 result remains the last passed archive gate. [Standard builds](capture)
