# Standard M1 release with bounded scan visits

The standard CLI was built from compiler `8423c35fd261fd67157560c7c912685d2fcb5c0c` for `aarch64-apple-darwin`. Its [SHA-256](compiler.sha256), [revision and tree](compiler.revision), [toolchain](toolchain.txt) and [artifact catalog](standard-artifacts.jsonl.gz) identify the build. The checkout used the pinned production sources, configurations and compile limits.

## Two-level archive under qualification

The [relocated package](mechdeflate.tar.gz) contains one `lib/libmechdeflate.a` for Apple arm64, its C header, [manifest](manifest.json), source snapshots, contracts, compiler reports and link map. Select Level 6 or Level 12 at context creation. The default is Level 12. The [archive SHA-256](archive.sha256) is `4983f48fc434e622ce49696fecb381b09564ec7fdf662ba3c9d5b9d81555aab4`.

The standard CLI emitted both standalone encoders and the two-level [replay](replay/). A fresh direct run of [the library builder](https://github.com/mech-lang/mech/blob/8423c35fd261fd67157560c7c912685d2fcb5c0c/libraries/mechdeflate/build-two-level.sh) supplied the relocated public package. Each member of the compressed distribution was checked against its on-disk counterpart. [Package verification](package-verification.stdout) compares both complete admission inventories, selected resources and v9 work across the four builds. Three tamper cases were rejected. The relocated alphabet witness returned 0 and 3.

Run the [build and qualification script](../build-and-qualify.sh) with the clean compiler checkout, evidence checkout, Cargo target directory and a fresh results path. The script uses the standard pinned release command, verifies the four packages and links the public consumers to the direct archive.

## Public qualification

The C11 consumer and Level 12 smoke passed. The Level 6 exact-stream gate failed on XML. The locked timing campaigns have not started. [Raw checks and all stream comparisons](public-checks/)

## Regression checks

All 181 tests passed in the standard [regression run](regressions/). The count includes 26 focused checks, 114 checked-entry tests, 29 invocation tests, five linked checks and seven packaging checks. The selected-work filter passed 44 tests already counted in that run. The two positive and five mutated literal-terminal programs passed in both forms. All 12 regenerated v8 digests matched and all three negative verifier tests passed.

The [separate source and bytecode replay](../verified-block-visits-v9/) records the complete admission inventories, selected resources and object agreement for both frozen encoders.

## Individual encoder checks

The two independent builds verify the frozen source, compiler configuration, limits and selected effects for each encoder. The two-level package is the distribution artifact. Both standalone builds exited successfully. Each archive contains exactly the program object checked in the source and decoded replays.

The [file-based replay](standalone/file-forms/results.json) uses the CLI’s filesystem resolver and the same source paths to preserve document and nominal type identities. The full admission inventories, program revisions, selected resources and object bytes agree across the standard CLI, source replay and decoded replay. The earlier in-memory probe used different document origins and produced the same object bytes.

| Level | Source scopes | Selected code bytes | Stack bytes | v9 nodes | Receipt |
| --- | ---: | ---: | ---: | ---: | --- |
| 6 | 209 | 194,328 | 6,016 | 1,445 | [Level 6](standalone/level6/verification.json) |
| 12 | 81 | 66,836 | 11,504 | 1,219 | [Level 12](standalone/level12/verification.json) |
