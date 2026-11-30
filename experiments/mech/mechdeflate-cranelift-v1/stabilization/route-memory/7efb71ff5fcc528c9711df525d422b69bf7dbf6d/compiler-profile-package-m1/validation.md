# Saved compiler profile package on Apple M1

The compiler and test commit is `7efb71ff5fcc528c9711df525d422b69bf7dbf6d`, tree `9268d138000bebc20553555b243377ec530f5dfb`.
The reviewed #1005 parent is `66ef018959f7511e28d97b556a4f81f007fa53a7`, tree `5d58463ed49bfa5549521f6dee11cfaf560f9c54`.
The benchmark branch starts at `d16063be327615ea5d93c2fc2d3602f789e6aed8`. [Parent PR](https://github.com/mech-lang/mech/pull/1005)

The release toolchain was nightly-2026-03-03 with locked dependencies. The encoder CLI uses the full compiler catalog and Cranelift build feature. The standard release CLI separately packaged a scalar source from another directory and replayed its bytecode.
[Host](host.txt) · [Scalar commands](scalar/commands.txt) · [Full CLI build](checks/full-current-build.log)

| Check | Passed | Evidence |
| --- | ---: | --- |
| Runtime profile unit tests | 13 | [profile-lib.log](checks/profile-lib.log) |
| Runtime config integration suites | 89 | [profile-integration.log](checks/profile-integration.log) |
| Build command and compact unit tests | 22 | [standard-build-library.log](checks/standard-build-library.log) |
| Compact CLI and existing resident build tests | 6 | [standard-cli.log](checks/standard-cli.log) |
| Feature-disabled CLI | 1 | [disabled-cli.log](checks/disabled-cli.log) |

Both the standard compact CLI and the build-only configuration passed type checking. The native codegen and module layout contracts passed.
[Compact type check](checks/check-compact.log) · [Build-only type check](checks/build-without-cranelift.log) · [Repository checks](checks/repository-contracts.log)

The existing resident build mode linked the scalar bytecode into a native application and ran it. The application returned 42.
[Resident canary](resident-canary/commands.txt) · [Output](resident-canary/run.log)

The scalar package and the small checked byte-append witness both retained Mech source provenance. Bytecode replay identifies its input as source-unpaired. The selected-profile test uses a length-branch byte append whose checked entry admits a root-tail profile.

The frozen encoder bytecode was verified at `c6529d934f020f07f8e59f13fab40927e066649e202269818ad3f009a942a8c3`. The running compiler was verified at `b2f0ec99c78ec34bdaef572043482deb0cca753e56e06332993c777d8ebc3274`.
Both CLI invocations returned 0. The replay ran from a different working directory after moving the package.
[Encoder command](encoder-command.txt) · [Relocation](relocation-command.txt) · [Replay command](replay-command.txt)

| Product | Bytes in both packages | SHA-256 |
| --- | ---: | --- |
| `program.o` | 157,264 | `e4325602c6a5a4507ba637eee5d34ada9bda77bbb334fefb8ff53324d720e214` |
| `metadata.json` | 379,847 | `c2448f4197863733301810dca0e8d721d1932afa32b5172e933843b07e2464ef` |
| `program.mecb` | 1,034,027 | `c6529d934f020f07f8e59f13fab40927e066649e202269818ad3f009a942a8c3` |
| `compiler.mcfg` | 68,881 | `30d16074a861a35cdab0306bcf1e0ae1e48fcd919edc7b448d9048e459c38348` |

All five selected profile files matched their declared, compiler-observed, and packaged digests. The nine portable files matched byte for byte. Both manifests list and verify every file except the manifest itself. The v3 raw-setting identities match the independently expanded recipe at each configuration's directory.
[Encoder manifest](encoder/manifest.json) · [Replay manifest](replay/manifest.json) · [Full file and identity receipt](qualification.json)

The actor delta converts 234 effective raw entries into 224 exact legacy compiler values. Six present keys become typed policy requests alongside their two absent defaults. Three selectors become five pinned bindings and the source/catalog overlap driver setting is removed. The historical runtime-build value of 12 inline owner records stays in the recipe evidence.
[Recipe conversion](recipe-conversion.json)
