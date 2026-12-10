# M1 selected phase and joined writer replay

The standard arm64 release build took 6m12s. The resulting executable passed 98 checked-entry tests and 28 invocation tests. The added regression checks that alias-forwarded loads still require the original selected address.

The Level 6 source audit still accounts for all 20,726 reachable actions across 210 bounded scopes and four inactive scopes. The new whole-writer constructor refused its copy-bound expression at action 1224. Both reduced writers reached the same selected matrix-index division. The reduced scan passed its first redundant indexed read and refused a native-width replacement store at action 660. Frozen Level 12 and the combined build still refused selection. All six outcomes, commands and inputs are retained. Archive qualification and timing remain pending.
