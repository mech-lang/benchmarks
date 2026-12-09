# M1 packet and pinned layout checkpoint

The standard M1 release CLI at `c30f2c47c7a38c6487d3ac75f0e665b50da50f41` has SHA-256 `acac9e38db88d02f347f0bd963b7c2cffb9b2c4fd5c9aa11264bba5ad5ee0c70`. All 109 regression checks passed, and all 12 refreshed v8 artifact identities match the seal. [Build and case results](result.json), [regressions](regressions), [v8 artifact map](observed-v8.json)

The reduced scan now reaches root lowering under its original frozen Level 12 configuration. The pinned block order maps to the emitted leaf's block heads, and the selected terminal helper passes its operand and guard checks. Root lowering refuses the configured scalar homes that exceed the reduced source's eligibility. [Pinned reduced scan log](capture/scan/build.stderr.gz)

Both reduced writers retain the explicit zero-filled allocation at their first sampler builder. The selected capacity expression is `1 + 255`, with byte stride, alignment and initialization flag all equal to one. This checkpoint's binder still expects the literal form of the capacity and records a refusal. [Literal writer log](capture/literal/build.stderr.gz), [standalone stored log](capture/stored/build.stderr.gz)

The Level 6 source replay binds the empty token seed, the zeroed match-history table, and the boundary samplers. The archived test inputs agree across source and decoded forms. The exact inventory lists the 174 remaining scopes needing exhaustive coverage at this checkpoint. [Source and decoded match entry](source-and-decoded/match-entry.json.gz), [remaining inventory](source-and-decoded/match-entry-remaining.json)

The Level 6 benchmark input stage verifies the archived actor and libdeflate bytes, all 81 fixture inputs and 12 Silesia files, and all 93 expected raw streams. The existing verification helper independently inflates both actors' outputs. The portable staging command reproduced the same receipt. It uses the archived, verified executables and collects zero timed calls. [Preflight receipt](level6-inputs/prepared.json), [stream identities](level6-inputs/verified.json)

Run the preflight wrapper with a checked-out copy of the pinned `level6-m1` recipe, the pinned Silesia corpus and a fresh output directory. Pass the benchmark commit recorded in `prepared.json` as `--campaign-commit`. [Preflight wrapper](level6-inputs/prepare-level6-inputs.py)

All six encoder builds returned exit 1 before package emission. The preceding row-join archive remains the latest relocated C11 witness. Production API qualification and both timing campaigns await the combined archive. [Frozen build outcomes](result.json), [witness receipt](../production-source-d4047bb/witness/verified.json)
