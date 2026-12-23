# Whole-process Mech AOT measurements on Apple M3

The [speed-oriented](build.json), [compact](compact/build.json) and [additional short](short/build.json) build records identify the source, compiler, object and executable used in each trial. They were frozen before measurement. All programs use [compiler revision ac1e2721b2](https://github.com/mech-lang/mech/tree/ac1e2721b2432f16e164040dfe17def5d7c00d68) and the standalone native host.

Each trial measures a fresh process from launch through exit. This includes worker startup, input, computation, output and shutdown. Offline builds, input generation and output validation fall outside this interval. The runner takes the shared timing lock, checks for competing builds and benchmarks, and checks AC power with Low Power Mode off. Each program gets eight full-size trials. Workload order reverses on alternate rounds.

## FASTA eligibility

The [FASTA workload](https://benchmarksgame-team.pages.debian.net/benchmarksgame/description/fasta.html) requires floating-point division and comparison for random letters. For all three implementations, `MECH_CONTROL_EXACT_FLOAT_COMPARE=0` disables integer threshold substitution during code generation. The runner checks the setting, object hash and recorded instruction counts against the object disassembly before executing any samples. These are static checks. Matching the expected output alone would miss the substitution.

The speed-oriented and additional short objects each contain 12 floating-point divides and 144 comparisons. The compact object contains four divides and eight comparisons. These are counts of instructions in the objects, not counts of operations during a run. Earlier December FASTA builds omitted this setting and are excluded from the published history and rankings.

## Reproduction

Use a clean compiler checkout with its Cargo dependencies cached, the macOS command-line tools, Homebrew GMP, Rust and Python 3.11 or newer. Set `MECH` to the compiler checkout and `BUILD` to a new directory. From the suite root, run the following on an Apple M3.

```sh
python3 tools/qualification/mech_aot_build.py "$MECH" "$BUILD/fast"
python3 tools/qualification/mech_aot_build.py "$MECH" "$BUILD/compact" --compact
python3 tools/qualification/mech_aot_build.py "$MECH" "$BUILD/short" --short
for variant in fast compact short
do
  python3 tools/qualification/mech_aot_run.py "$BUILD/$variant" "$BUILD/$variant/runs.json" --samples 8
done
```

The [speed-oriented](runs.json), [compact](compact/runs.json) and [additional short](short/runs.json) records include individual whole-process durations, power checks, bounded cases and full-output hashes. The [catalog selection](admission.json) records which eligible program has the lowest median and which has the fewest normalized source lines. Ties in source length are resolved by median time.
