# Standard M1 release with bounded scan visits

The standard CLI was built from compiler `8423c35fd261fd67157560c7c912685d2fcb5c0c` for `aarch64-apple-darwin`. Its [SHA-256](compiler.sha256), [revision and tree](compiler.revision), [toolchain](toolchain.txt) and [artifact catalog](standard-artifacts.jsonl.gz) identify the build. The checkout used the pinned production sources, configurations and compile limits.

## Regression checks

All 181 tests passed in the standard [regression run](regressions/). The count includes 26 focused checks, 114 checked-entry tests, 29 invocation tests, five linked checks and seven packaging checks. The selected-work filter passed 44 tests already counted in that run. The two positive and five mutated literal-terminal programs passed in both forms. All 12 regenerated v8 digests matched and all three negative verifier tests passed.

The [separate source and bytecode replay](../verified-block-visits-v9/) records the complete admission inventories, selected resources and object agreement for both frozen encoders.
