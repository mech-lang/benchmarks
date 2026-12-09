# MechDeflate checked library progress on M1

The relocated stored-block archive linked into a standalone C11 program and passed independent inflation, alias, work denial, backing denial, retry and result release checks. Its archive digest is in [diagnostic-inputs.json](diagnostic-inputs.json), with output in [stored-control.log](stored-control.log). The archived control and its C11 consumer remain in the earlier receipt. [Stored package](../mechdeflate-library-release/stored-witness/) · [C11 consumer](../mechdeflate-library-release/consumer.c)

## Published compiler candidate

Compiler commit `4ed396bb2e8e994c8dc5ef0aded5e983084a5a14` has tree `268b20d12d71b1c2847420a0b2e7ce30a384b4e7`. An isolated harness ran the production checked emitter with the saved configurations and finite compile limits. It used the intrinsic catalog for the encoder and Cranelift test programs. All 11 focused tests passed, including ten counter observations and the separate JIT scan cases. The frozen Level 12 sampler and reducer remain consumed, and its sampler still attributes exactly read 435. The repository boundary audit passed and the sealed v8 verifier retained its prior results, including the 50 regression records and limits-snapshot record. The standard release CLI rebuild and a fresh run of those regressions remain pending after the full-catalog dependency build failed on M1. [Compiler commit](https://github.com/mech-lang/mech/commit/4ed396bb2e8e994c8dc5ef0aded5e983084a5a14) · [Pinned evidence](candidate/pins.json) · [Focused execution](candidate/focused-jit.log.gz) · [Prior qualification](../checked-byte-table-reduction/qualification.json)

Checked admission for the unchanged Level 6 source now proves the uniform initializer, the prefix read and the 511-byte cap on the short-input call. It reaches `level6-repeat-sample` at 778 → 777. That scan needs the 128-position window bound and the live history row's index and ownership proof. [Level 6 admission](candidate/level-6-report.json.gz)

Run `python3 verify-candidate.py` for offline verification. Run `bash replay-candidate.sh /path/to/compiler` for the standard source builds. Replay checks the compiler revision, tree, clean checkout and frozen input digests before compiling. The pinned diagnostic output and the normal release CLI command are both retained.

## First open Level 12 obligation

The sealed byte-table receipt supplies the unchanged before record, Git blob `93f2caa1e5c2890c50a11efd419172fdd10d85cc`. Checked admission still stops at `optimal-block-loop` backedge 476 → 475. The candidate recognizes the unit cursor step at 2139, the zero fallback after the cache pointer guard at 1944, the fresh payload width and the separate returned cursor. It still needs to tie the returned cache and pointer to the latest successful match write on all paths, verify the reused payload width, and prove `0 < decoded_skip <= input_length - next_position` on 2158 → 2481. The entry and ordinary continuation bounds are also open. The combined archive, relocated encoder consumer and direct timings remain pending. [Before record](candidate/before.stderr.gz) · [Level 12 admission](candidate/level-12-report.json.gz) · [Lowered scan](../checked-tail-scan-composition/encoder-plan-excerpt.txt)

The three-session schedule was recovered from the sealed F records. The schedule digest and stored control digest are pinned in this checkpoint. No new timing was performed.

## Whole-entry proof witness

The earlier CLI at compiler commit `c36a3306f2ffbc26e36a9c8c2bdfa3412d3a9c32` refused a small two-loan program that samples input into a private byte table, sums the entries and appends one byte to the caller's prefix. The sampler at 28 → 27 and the reduction were both certified and consumed, and the inventory listed zero remaining nested-loop obligations. Whole-entry ownership, work composition and selected-code costing still prevented archive emission. The witness is independent of the encoder's per-block scan.

With the earlier CLI and the original Level 12 compile limits, run `--emit compact-library` on the source below and pass the witness configuration as `--compiler-config`. The saved inventory records local proofs, their consumption and the absence of an entry contract. [Source](entry-composition/entry_composition.mec) · [Configuration](entry-composition/compiler.mcfg) · [Compiler output](entry-composition/stderr.gz)

The isolated replay of the pinned compiler reproduced the same witness refusal. The next compiler commit admits the initializer, sampler, reduction and owned append together. Its Cranelift object ran through the stock public C interface after relocation. The original witness source, configuration and limits were preserved. [Isolated witness and replay](entry-composition/m1-isolated/)

## Level 6 library admission

The executable comparison is in the published Level 6 benchmark record. The retained compiler from the Level 12 checkpoint was used to diagnose checked admission for the published Level 6 source on M1. [Level 6 benchmark](../../../level6-m1/final-parallel/)

| Source | Compile limit and change | Checked library result |
| --- | --- | --- |
| Frozen assembled Level 6 | 16,384 canonical blocks | Requires 21,059 blocks |
| Frozen assembled Level 6 | 32,768 canonical blocks | Site 96 refuses the zero-filled range used by the sampler at 98 → 97 |
| Initializer control | Use an equivalent filtered zero range | The first sampler passes and the direct prefix read at 196 → 195 is refused |
| Prefix control | Also use the existing guarded access for the prefix | The prefix reduction passes and the caller bound at site 302 is refused |
| Caller cap control | Also state the existing bound in the short-input arm | Earlier samplers and short prefix reads pass. The first refusal reaches a nested scan at 811 → 810 |

The example below replays the frozen-source refusal. Start from compiler source revision `c36a3306f2ffbc26e36a9c8c2bdfa3412d3a9c32` to build the diagnostic CLI with the pinned command. Use a clean Level 6 source checkout at `919feb53c56d1dac9467104dcc463a66dffc4591` to assemble input and resolve the saved configuration. The Level 6 diagnostic limit is independent of the eight Level 12 release inputs.

```sh
cargo +nightly-2026-03-03 build --release --locked --offline -p mech \
  --no-default-features --features full_compiler,cranelift_build --bin mech
```

From the Level 6 source checkout, set `MECH_DIAGNOSTIC` to that compiler and `RECEIPT` to this evidence directory.

```sh
work=$(mktemp -d)
python3 libraries/mechdeflate/assemble-level6.py > "$work/mechdeflate_level6.mec"
"$MECH_DIAGNOSTIC" --no-config build "$work/mechdeflate_level6.mec" \
  --backend cranelift --emit compact-library \
  --compiler-config libraries/mechdeflate/level6.mcfg \
  --native-compile-limits "$RECEIPT/level6/native-compile-limits.json" \
  --out "$work/package"
```

For each control, apply its patch to a fresh copy of the assembled source and compile that copy with the same settings. The three patches each start from the frozen assembled source. The hashes cover the raw logs and patches. All five checked builds exited with code 1, before archive assembly. The controls left the published encoder inputs intact.

## Combined package

The planned C surface selects a checked Level 6 or Level 12 module when a context is created. The existing context constructor defaults to Level 12 and both levels use the existing invocation and result functions. Use the same runtime and allocator for both modules and retain independent module and input digests. Qualify the resulting archive through its C interface after both checked source builds pass.
