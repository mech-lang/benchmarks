# Composition test placement correction

The corrected compiler-and-test commit is `5075cc761efdcf0c0217fa4d4abed1c9d7db5e58`, tree `224c70b7b10d5bef55884c2d6020a0ae6b6c6f11`.
Exact resolution and API heads are `8010a6ab98baccb8f9e73b499bb997c17b82fc38` and `55868e88f37483fe725d5baef7915495dab2b410`.

The migration moved the legacy cleanup schedule check out of the Linux composition suite. The suite selected 654 tests against its 655-test inventory. The correction restores the check under the existing route-sequence selector and keeps the typed input accessor as the test subject.
[First CI run](https://github.com/mech-lang/mech/actions/runs/46480052889/job/142082609529) · [Exact test-only diff](test-source.diff)

| Revision | M1 checks after the correction |
| --- | --- |
| Resolution | [Both affected tests passed](resolution-cleanup.log) |
| API | [Both affected tests passed](api-cleanup.log) |
| Validation | [26 focused tests passed](validation-focused.log) · [Compiler feature](canonical-native-program.log) · [Runtime feature](canonical-native-program-runtime.log) |

The compiler and the other behavior selectors are unchanged. The full encoder and public linked checks retain their results at the original source pin `0549af2d3330b861face0e520518221554ebd72e`. [Original validation](https://github.com/mech-lang/benchmarks/blob/090873794b7f18c409b7ca51aa6719f1006b1cb9/experiments/mech/mechdeflate-cranelift-v1/stabilization/route-memory/0549af2d3330b861face0e520518221554ebd72e/compiler-policy-m1/validation.md)

The pinned rebuild checked all three artifact hashes and passed 26 runtime-support tests. [Rebuild invocation](candidate-rebuild-command.txt) · [Rebuild log](candidate-rebuild.log) · [Receipt](rebuild/receipt.json)

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `program.o` | 157,264 | `e4325602c6a5a4507ba637eee5d34ada9bda77bbb334fefb8ff53324d720e214` |
| `metadata.json` | 379,847 | `c2448f4197863733301810dca0e8d721d1932afa32b5172e933843b07e2464ef` |
| `program.mecb` | 1,034,027 | `c6529d934f020f07f8e59f13fab40927e066649e202269818ad3f009a942a8c3` |

The rebuilt ordinary compiler matches the originally measured executable byte for byte. The four sealed pairs apply to the same executable.
Median paired elapsed change was +11.105 ms (+0.515%).
Median paired peak RSS change was +294,912 bytes (+0.075%).
[Paired deltas and review flags](results.json) · [Original raw observations](https://github.com/mech-lang/benchmarks/blob/090873794b7f18c409b7ca51aa6719f1006b1cb9/experiments/mech/mechdeflate-cranelift-v1/stabilization/route-memory/0549af2d3330b861face0e520518221554ebd72e/compiler-policy-m1/validation.md)
Both metrics stayed below the engineering review threshold.
