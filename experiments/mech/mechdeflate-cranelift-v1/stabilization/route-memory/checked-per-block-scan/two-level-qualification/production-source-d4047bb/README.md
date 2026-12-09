# M1 packed-path and Level 6 screening checkpoint

The standard release CLI at `d4047bb40cd83f59a4705fd2ef2b355c63f401a6` built on the M1. The checked row-join archive was emitted, relocated, linked from C11, and verified against its actual archive bytes. The exact boundary remained 17,506 work units and 1,219 backing bytes. Both tamper checks passed. The retained archive SHA-256 is `490f7119be3fb7bca8132d1bcf64894c660bb13860d8bd69a0ca084c77889ff4`. [Build and input hashes](result.json), [row-join receipt](witness/verified.json), [retained archive path](witness/retained-artifact.txt)

The frozen Level 12 compiler replay covers 72 of 81 invocation bounds and 484 of 606 local effects. The backward parse path has at most `26N` visits and `13N` appends across the call. Its U64 node row has an exact initialized extent and a clipped capacity. The next uncovered loop is scope 32 at header 3133. [Source and decoded replay](source-and-decoded/packed-path.json), [14 mutations](source-and-decoded/packed-path-mutations.log)

The Level 6 screening proof covers five scopes and 171 reachable actions. It binds the sampled source position, positive clipped advance, two reductions and current 256-byte row. The focused replay includes two positives and four changes that remove the new proof. [Level 6 screening receipt](source-and-decoded/level6-screening.json.gz)

The reduced scan has all 35 scope bounds and 288 local effects. The pinned layout retains 321 block starts and the emitted leaf has 320. Both writers are source-complete and retain all root header markers. The missing backedge markers belong to the two sampler comprehensions selected for zero-filled allocation. [Standard build logs](capture), [source and decoded collection terminators](diagnostic/collection-source.log)

All 105 checks passed and all 12 regenerated v8 artifact digests match the seal. The six encoder builds returned exit 1. Production C11, the public smokes and the timing campaigns await the combined archive. [Regression results](regressions), [v8 digest map](observed-v8.json), [six build results](result.json)
