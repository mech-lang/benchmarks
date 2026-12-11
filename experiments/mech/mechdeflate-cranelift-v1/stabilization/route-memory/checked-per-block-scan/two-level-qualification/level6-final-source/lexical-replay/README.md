# Level 6 document identity

[Package builder](https://github.com/mech-lang/mech/commit/b6af31dca853f246aa250532952c34550e2303be) · [Six diagnostic compilations](comparison.json)

The same assembled source at one path produced identical revisions, bytecode, constants and native plans in three trials. Three further paths each produced a distinct revision, bytecode, constant ordering and plan. The diagnostic uses the retained frontend and records the native plan before code selection. The source SHA-256 was identical across all six trials.

For final Level 6 qualification, pass the same standalone source path to both combined builds. Each package build compares that file byte for byte with a fresh assembly before compiling. Running the builder with only a compiler and output directory still assembles its own source. The package checks compare complete inventory, selected resources and serialized work across all three builds.
