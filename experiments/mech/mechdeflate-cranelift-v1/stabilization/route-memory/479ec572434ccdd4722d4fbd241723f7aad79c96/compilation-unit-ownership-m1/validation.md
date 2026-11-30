# Compact compilation unit ownership validation

Baseline `b195551e263a777df5dc8d37855427d0b9000d54` and candidate `479ec572434ccdd4722d4fbd241723f7aad79c96` ran on a native Apple M1.
The pinned recipe changed only its compiler source revision. Both rebuilds passed all 26 runtime-support tests.
The GitHub Actions merge ref `5de12ffe47728b4cefdf546bd6cede0ab786fe23` has the candidate's source tree.
[Architecture](https://github.com/mech-lang/mech/blob/479ec572434ccdd4722d4fbd241723f7aad79c96/docs/design/native-compiler-architecture.md#compact-compilation-units) · [Host and toolchain](host.txt) · [CI](https://github.com/mech-lang/mech/actions/runs/46367493291)

| Check | Baseline | Candidate |
| --- | --- | --- |
| Certified scalar primitives | [1 passed](baseline/scalar-primitives.log) | [1 passed](candidate/scalar-primitives.log) |
| Checked scalar denial | [1 passed](baseline/scalar-denial.log) | [1 passed](candidate/scalar-denial.log) |
| Program denial and recovery | [1 passed](baseline/program-denials.log) | [1 passed](candidate/program-denials.log) |
| Arithmetic denial after a library call | [1 passed](baseline/program-library-denial.log) | [1 passed](candidate/program-library-denial.log) |
| Secured k-nucleotide | [1 passed](baseline/secured-knucleotide.log) | [1 passed](candidate/secured-knucleotide.log) |
| Secured denial and recovery | [1 passed](baseline/secured-recovery.log) | [1 passed](candidate/secured-recovery.log) |
| Independent artifact producer | [1 passed](baseline/independent-producer.log) | [1 passed](candidate/independent-producer.log) |
| Public linked k-nucleotide | [1 passed](baseline/public-linked-knucleotide.log) | [1 passed](candidate/public-linked-knucleotide.log) |
| Compiler-only library | [passed](baseline/compiler-feature.log) | [passed](candidate/compiler-feature.log) |
| Runtime-only library | [passed](baseline/runtime-feature.log) | [passed](candidate/runtime-feature.log) |
| Coordinator and focused ownership checks | [5 passed, 1 ignored](baseline/coordinator.log) | [16 passed, 1 ignored](candidate/focused.log) |
| Phase-family lifetime and speculation | | [2 passed](candidate/family-lifetimes.log) |
| Full encoder profile and retry test | | [1 passed](qualified-encoder.log) |

The test commands appear at the start of each log. The candidate's focused group includes the coordinator checks once.

## Fixed artifacts

| Artifact | Bytes on both revisions | SHA-256 |
| --- | ---: | --- |
| `program.o` | 157,264 | `e4325602c6a5a4507ba637eee5d34ada9bda77bbb334fefb8ff53324d720e214` |
| `metadata.json` | 379,847 | `c2448f4197863733301810dca0e8d721d1932afa32b5172e933843b07e2464ef` |
| `program.mecb` | 1,034,027 | `c6529d934f020f07f8e59f13fab40927e066649e202269818ad3f009a942a8c3` |

[Baseline rebuild](baseline-rebuild.log) · [Candidate rebuild](candidate-rebuild.log)

## Compiler cost on M1

One warmup per compiler preceded four source-to-artifact pairs. Each sample used the selected word-mismatch-order configuration.
The recorded command uses the existing `ordinary_compiler_inputs` and `measure_ordinary_compiler` helpers from the pinned rebuild tool. The former binds the checkout, rebuild output, recipe, and benchmark experiments directory. The latter takes those inputs and a new sample directory.
[Invocation](compiler-cost-command.txt) · [Pinned rebuild tool](https://github.com/mech-lang/benchmarks/blob/8c0fef89bac508e7cc7508c9255e2f90f5bb21f6/experiments/mech/mechdeflate-cranelift-v1/rebuild.py)

| Pair | Order | Baseline elapsed (ms) | Candidate elapsed (ms) | Baseline peak RSS (bytes) | Candidate peak RSS (bytes) |
| --- | --- | ---: | ---: | ---: | ---: |
| 1 | Baseline then candidate | 2159.347 | 2161.279 | 393,216,000 | 393,183,232 |
| 2 | Candidate then baseline | 2158.814 | 2160.224 | 393,543,680 | 393,232,384 |
| 3 | Baseline then candidate | 2161.301 | 2162.102 | 393,183,232 | 393,265,152 |
| 4 | Candidate then baseline | 2159.786 | 2166.183 | 393,527,296 | 393,609,216 |

The candidate's median paired elapsed change was +1.670 ms (+0.077%).
The median paired peak RSS change was +24,576 bytes (+0.006%).
Percentages are the medians of each pair's change divided by its baseline observation.
Both median increases were below the 5% engineering review threshold.
[Raw samples and warmups](compiler-cost/compiler-cost.json) · [Paired deltas and review flags](results.json)

### Timing helper source

The as-run command references the local `sample-compiler-cost.py`. The source below is from that original helper, SHA-256 `8fa5092bebcab1d23a473bdb1dd16e6ba35747493eb0c854edeefce9ca4b4f80`. It imports `ordinary_compiler_inputs` to bind the recipe and `measure_ordinary_compiler` to execute and record each sample. [As-run command](compiler-cost-command.txt) · [Pinned rebuild helpers](https://github.com/mech-lang/benchmarks/blob/8c0fef89bac508e7cc7508c9255e2f90f5bb21f6/experiments/mech/mechdeflate-cranelift-v1/rebuild.py)

```python
from pathlib import Path
from statistics import median
import sys

from rebuild import PARENT, checked, measure_ordinary_compiler, ordinary_compiler_inputs, read, sha, write

baseline, candidate, baseline_build, candidate_build, baseline_recipe, candidate_recipe, output = (
    Path(arg).resolve() for arg in sys.argv[1:]
)
before_recipe = read(baseline_recipe)
after_recipe = read(candidate_recipe)
assert before_recipe == {**after_recipe, "source_commit": before_recipe["source_commit"]}
actors = {
    "F": ordinary_compiler_inputs(baseline, baseline_build, baseline_recipe, PARENT),
    "C": ordinary_compiler_inputs(candidate, candidate_build, candidate_recipe, PARENT),
}
before, after = actors.values()
assert before[2] == after[2] and before[1][2] == after[1][2]
assert before[3]["configuration_sha256"] == after[3]["configuration_sha256"]
assert before[3]["source_sha256"] == after[3]["source_sha256"]
assert before[3]["artifacts"] == after[3]["artifacts"]
flags = {name for name in before[2] if name.startswith("MECH_")}
assert all("REPORT" not in name and "CENSUS" not in name for name in flags), sorted(flags)

output.mkdir()

def collect(group, name):
    folder = output / group / name
    result = measure_ordinary_compiler(folder, actors[name])
    result["artifact_sizes"] = {file: (folder / "frontend" / file).stat().st_size
                                for file in result["artifacts"]}
    result["process_log_sha256"] = sha(folder / "process.log")
    write(folder / "sample.json", result)
    return result

warmups = {name: collect("warmup", name) for name in ("F", "C")}
pairs = []
for index, order in enumerate((("F", "C"), ("C", "F"), ("F", "C"), ("C", "F")), 1):
    samples = {name: collect(f"pair-{index}", name) for name in order}
    before_sample, after_sample = samples["F"], samples["C"]
    pairs.append({
        "order": order,
        "samples": samples,
        "candidate_minus_baseline_ns": after_sample["elapsed_ns"] - before_sample["elapsed_ns"],
        "candidate_minus_baseline_peak_rss_bytes":
            after_sample["maximum_resident_bytes"] - before_sample["maximum_resident_bytes"],
    })

summary = {
    "source_commits": {"F": before_recipe["source_commit"], "C": after_recipe["source_commit"]},
    "source_sha256": before[3]["source_sha256"],
    "configuration_sha256": before[3]["configuration_sha256"],
    "warmups": warmups,
    "pairs": pairs,
    "median_paired_delta_ns": median(pair["candidate_minus_baseline_ns"] for pair in pairs),
    "median_paired_delta_peak_rss_bytes": median(pair["candidate_minus_baseline_peak_rss_bytes"] for pair in pairs),
}
write(output / "compiler-cost.json", summary)
```
