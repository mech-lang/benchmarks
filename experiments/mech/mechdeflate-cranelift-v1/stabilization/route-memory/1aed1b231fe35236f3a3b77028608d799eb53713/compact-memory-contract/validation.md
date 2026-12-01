# Compact memory contract on Apple M1

The tested source is `1aed1b231fe35236f3a3b77028608d799eb53713`, tree `bfcd31c73b880bdb9c1ddb3d7fa1216bac987813`.
It builds on #1006 at `69636b11e892e4f39c1676ee9b3f410910760e91`. The evidence branch starts at `73e8e4ebfa841cd0c2ad288c06c3cf1e8e339a77`.
The encoder and codec were run once at the initial code pin. The later change is a hex-formatting fix in the linked test only.
The final release compiler matches the executing encoder compiler byte for byte, and the codec runtime source and inputs match exactly.
[Initial test build failure](checks/first-attempt/linked-witness.log) · [Test delta](checks/test-digest-format-fix.diff) · [Compiler equivalence](encoder/equivalence.sha256)
The Rust toolchain was nightly-2026-03-03. The Cargo tests and encoder build used locked release dependencies.
[Source and toolchain](source-host.txt)

| Check | Passed | Evidence |
| --- | ---: | --- |
| Compact runtime | 35 | [Cargo log](checks/compact-runtime.log) |
| Linked original source and decoded bytecode | 1 | [Cargo log](checks/linked-witness.log) |
| Feature-absent standalone diagnostics | 26 | [Rust log](checks/standalone-runtime-tests.log) |
| Compact runtime with 12 caller owner records | 35 | [Rust log](checks/bounded-12.log) |

Runtime-only feature checking, native-codegen, module-layout and unsafe-boundary checks passed.
The standalone runtime also linked without the canonical runtime feature or a mech-core dependency.
[Feature check](checks/runtime-only.log) · [Repository contracts](checks/repository-contracts.log)

The linked append exercised both source and decoded bytecode through configured Cranelift objects and a runtime-only host.
Each call sequence returned success, ALLOCATION (0x19402) at origin 8, then success. The input, prior result and sentinel survived the denial.
The two 16-byte output claims stayed live after the heap and its owner storage were gone. Releasing the owners took the account from 32 bytes to 16 and then zero.
[Linked witness and binary hashes](checks/linked-witness.log)

Parent and candidate layouts match with both owner storage sizes. Heap is 152 bytes, Owners and Views are 48 bytes, Counters is 56 bytes, and the generated counter displacement is 56 bytes.
[Parent](layout/parent-default.csv) · [Candidate](layout/candidate-default.csv) · [12-record comparison](layout/candidate-12.csv)

The snapshot of the compiler, saved configuration and both kinds of runtime support are pinned independently.
The executing CLI was `d65e4334f9d8a8a83d16ccc21d4e573513f92506f9386702c2b5b1f705fd3ffd`.
[Encoder commands](encoder/encoder.command) · [Package receipt](encoder/artifacts.json) · [Runtime bindings](acceptance.json)

| Product | Bytes | SHA-256 |
| --- | ---: | --- |
| `program.o` | 157,264 | `e4325602c6a5a4507ba637eee5d34ada9bda77bbb334fefb8ff53324d720e214` |
| `metadata.json` | 379,847 | `c2448f4197863733301810dca0e8d721d1932afa32b5172e933843b07e2464ef` |
| `program.mecb` | 1,034,027 | `c6529d934f020f07f8e59f13fab40927e066649e202269818ad3f009a942a8c3` |
| `compiler.mcfg` | 68,881 | `30d16074a861a35cdab0306bcf1e0ae1e48fcd919edc7b448d9048e459c38348` |

The object, descriptor and bytecode match the frozen M1 package exactly. All five compiler-observed profile digests match the selected files and package pins.
[Encoder manifest](encoder/manifest.json)

The fixed encoder admitted one untimed repeated-32769 call with a 256 MiB account. It returned status and origin zero.
Its 47 compressed bytes match the retained diagnostic output. An independent raw DEFLATE inflate reproduced the 32,769-byte input.
The account held 1,112 bytes of infrastructure and 32,804 bytes of result capacity after private cleanup. It retained only the 32,804-byte result after heap teardown and returned to zero when the result dropped.
[Fixture pins](codec/fixture.json) · [Call](codec/witness.log) · [Inflation](codec/inflation.json) · [New support binary hashes](codec/runtime-bindings.sha256)

The runtime qualification is for Apple M1. Historical performance runs remain tied to their original runtime actors.
