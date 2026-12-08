# MechDeflate checked library progress on M1

The relocated stored-block archive linked into a standalone C11 program and passed independent inflation, alias, work denial, backing denial, retry and result release checks. Its archive digest is in [diagnostic-inputs.json](diagnostic-inputs.json), with output in [stored-control.log](stored-control.log). The archived control and its C11 consumer remain in the earlier receipt. [Stored package](../mechdeflate-library-release/stored-witness/) · [C11 consumer](../mechdeflate-library-release/consumer.c)

## First open Level 12 obligation

The [sealed byte-table receipt](../checked-byte-table-reduction/) supplies the unchanged before record, Git blob `93f2caa1e5c2890c50a11efd419172fdd10d85cc`. It consumed the sampler at 362 and reducer at 413 and attributed the sampler's sole consuming read to 435. Checked admission stopped at the `optimal-block-loop` backedge 476 → 475. The open fact on 2158 → 2481 is `0 < decoded_skip <= input_length - next_position` with the cache read and both payload paths accounted for. The [lowered excerpt](../checked-tail-scan-composition/encoder-plan-excerpt.txt) records the cursor and rewind paths. The focused proof is pending. The original optimized archive, relocated optimized consumer and direct timing are pending.

The three-session schedule was recovered from the sealed F records. The schedule digest and stored control digest are pinned in this checkpoint. No new timing was performed.

## Whole-entry proof witness

The same compiler refused a small two-loan program that samples input into a private byte table, sums the entries and appends one byte to the caller's prefix. The sampler at 28 → 27 and the reduction were both certified and consumed, and the inventory listed zero remaining nested-loop obligations. Whole-entry ownership, work composition and selected-code costing still prevented archive emission. The witness is independent of the encoder's per-block scan.

With the same compiler and the original Level 12 compile limits, run `--emit compact-library` on the source below and pass the witness configuration as `--compiler-config`. The saved inventory records local proofs, their consumption and the absence of an entry contract. [Source](entry-composition/entry_composition.mec) · [Configuration](entry-composition/compiler.mcfg) · [Compiler output](entry-composition/stderr.gz)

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
