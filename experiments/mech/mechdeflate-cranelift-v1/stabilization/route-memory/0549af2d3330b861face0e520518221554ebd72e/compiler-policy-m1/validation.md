# Compact compiler policy validation

The native Apple M1 comparison used baseline `479ec572434ccdd4722d4fbd241723f7aad79c96` and compiler-and-test commit `0549af2d3330b861face0e520518221554ebd72e`.
The baseline executable and recipe match the sealed ownership receipts. The candidate recipe changes only the compiler source revision.
[Sealed baseline validation](https://github.com/mech-lang/benchmarks/blob/6dec0615837136701ec6c1b8670636e6d2239ba8/experiments/mech/mechdeflate-cranelift-v1/stabilization/route-memory/479ec572434ccdd4722d4fbd241723f7aad79c96/compilation-unit-ownership-m1/validation.md) · [Baseline verification](baseline-provenance.txt) · [Host and toolchain](host.txt)

| Layer | Source commit | Focused checks | External caller | Compiler and runtime features |
| --- | --- | --- | --- | --- |
| Resolution | `4e31184382576d5e594f351b2c563a7628a75744` | [19 passed, 1 ignored](resolution/focused.log) |  | [Compiler](resolution/compiler-feature.log) · [Runtime](resolution/runtime-feature.log) |
| API | `65ea22b84ae5196234fa9a03996fc2b3854f3dc2` | [15 passed, 1 ignored](api/focused.log) | [1 passed](api/external-policy-caller.log) | [Compiler](api/compiler-feature.log) · [Runtime](api/runtime-feature.log) |
| Validation | `0549af2d3330b861face0e520518221554ebd72e` | [26 passed, 1 ignored](validation/focused.log) | [1 passed](validation/external-policy-caller.log) | [Compiler](validation/compiler-feature.log) · [Runtime](validation/runtime-feature.log) |

The candidate's focused invocation includes the coordinator group, original and decoded scalar and numeric witnesses, and the worker and body-sharing checks.
The nullary fixture's read-only checked child returns a scalar and uses the compact root. The view-and-sum fold emits a numeric phase with nonempty machine code. The two admission probes use the frozen baseline compiler.
[Nullary admission](numeric-nullary-admission.log) · [Fold admission](numeric-view-fold-admission.log)

| Final behavior selector | Outcome |
| --- | --- |
| Certified scalar primitives | [1 passed](validation/scalar-primitives.log) |
| Checked scalar denial | [1 passed](validation/scalar-denial.log) |
| Program denial and recovery | [1 passed](validation/program-denials.log) |
| Arithmetic denial after a library call | [1 passed](validation/program-library-denial.log) |
| Secured k-nucleotide | [1 passed](validation/secured-knucleotide.log) |
| Secured denial and recovery | [1 passed](validation/secured-recovery.log) |
| Independent artifact producer | [1 passed](validation/independent-producer.log) |
| Public linked k-nucleotide | [1 passed](validation/public-linked-knucleotide.log) |
| Full encoder with typed requests and cached failure | [1 passed](validation/qualified-encoder.log) |

The full encoder compares the seven typed requests with legacy settings at worker counts 0, 1, 2 and 4. Each typed run omits all eight migrated raw keys and checks the exact legacy object and descriptor. The test checks the distinct serial descriptor and the pinned bytecode hash.

## Fixed artifacts

| Artifact | Bytes on both revisions | SHA-256 |
| --- | ---: | --- |
| `program.o` | 157,264 | `e4325602c6a5a4507ba637eee5d34ada9bda77bbb334fefb8ff53324d720e214` |
| `metadata.json` | 379,847 | `c2448f4197863733301810dca0e8d721d1932afa32b5172e933843b07e2464ef` |
| `program.mecb` | 1,034,027 | `c6529d934f020f07f8e59f13fab40927e066649e202269818ad3f009a942a8c3` |

The candidate rebuild passed all 26 runtime-support tests.
[Candidate rebuild command](candidate-rebuild.log) · [Candidate runtime checks](candidate-rebuild/runtime-tests.log)

## Compiler cost

One warmup per compiler preceded four measured source-to-artifact pairs. The historical helper labels the baseline F and the candidate C.
[As-run command](compiler-cost-command.txt) · [Existing helper source](https://github.com/mech-lang/benchmarks/blob/9e008a315ad84b100c86578b0a2d694c3fff3069/experiments/mech/mechdeflate-cranelift-v1/stabilization/route-memory/479ec572434ccdd4722d4fbd241723f7aad79c96/compilation-unit-ownership-m1/validation.md#timing-helper-source)

| Pair | Order | Baseline elapsed (ms) | Candidate elapsed (ms) | Baseline peak RSS (bytes) | Candidate peak RSS (bytes) |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | Baseline then candidate | 2170.468 | 2150.913 | 393,068,544 | 393,347,072 |
| 2 | Candidate then baseline | 2159.052 | 2168.245 | 393,035,776 | 393,347,072 |
| 3 | Baseline then candidate | 2154.827 | 2167.844 | 393,363,456 | 393,363,456 |
| 4 | Candidate then baseline | 2157.890 | 2189.528 | 393,035,776 | 393,347,072 |

Median paired elapsed change was +11.105 ms (+0.515%).
Median paired peak RSS change was +294,912 bytes (+0.075%).
Percentages are the medians of each pair's change divided by its baseline observation.
[Raw pairs and warmups](compiler-cost/compiler-cost.json) · [Paired deltas and review flags](results.json)
Both metrics stayed below the engineering review threshold.
