# Final Level 6 source port on M1

[Source revision](https://github.com/mech-lang/mech/commit/c14d3430a41c33c40de0c56550c9aa4b999f7178) imports the final serial parent’s Mech source fragment and configuration from the [parallel worker archive](../../../../../level6-m1/final-parallel/). The approved compiler ceilings are 81,920 control blocks and 512 MiB of current-visit definition storage. The production code and stack ceilings are 16 MiB and 64 KiB.

The [fresh diagnostic object](diagnostic/compact-artifact.tar.gz) was emitted by the standard Cranelift CLI identified in this directory. Its [fixture worker](diagnostic/source-worker.gz) links one complete object and the original fixture support. All 93 streams match the later serial parent and final parallel worker. The public static archive and parallel producer scheduling require separate qualification.

| Suite | Matches required streams | Identical to libdeflate | Smaller | Mech bytes | libdeflate bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fixtures | 81/81 | 74 | 7 | 2,555,263 | 2,555,922 |
| Silesia | 12/12 | 12 | 0 | 67,509,984 | 67,509,984 |

[Per-case stream hashes and independent inflation](streams.json) · [Source, configuration, limits and checks](verification.json)

## Replay

Use the final parallel replay’s verified inputs directory, the recorded release CLI, the compiler checkout at the source revision and a fresh output directory. The following commands reproduce the diagnostic linkage on Apple arm64.

```sh
lib="$MECH_CHECKOUT/libraries/mechdeflate"
python3 "$lib/assemble-level6.py" > "$OUT/mechdeflate_level6.mec"
"$CLI" --no-config build "$OUT/mechdeflate_level6.mec" --backend cranelift \
  --emit compact-artifact --compiler-config "$lib/level6.mcfg" --out "$OUT/diagnostic"
cc -arch arm64 -mmacosx-version-min=15.0 -O2 -std=c17 -Wall -Wextra -Werror \
  -c "$INPUTS/link/fixture-host.c" -o "$OUT/fixture-host.o"
cc -arch arm64 -mmacosx-version-min=15.0 -Wl,-dead_strip "$OUT/fixture-host.o" \
  "$INPUTS/link/fixture-mech.a" "$OUT/diagnostic/program.o" \
  "$INPUTS/link/mimalloc-2.1.7.o" -o "$OUT/source-worker"
"$CLI" --no-config build "$OUT/mechdeflate_level6.mec" --backend cranelift \
  --emit compact-library --compiler-config "$lib/level6.mcfg" \
  --native-compile-limits "$lib/level6-native-compile-limits.json" --out "$OUT/checked"
```

The [checked receipts](checked/) retain all three outcomes. The original policy rejected 417,033,760 required bytes of proof storage. Raising only that allowance exposed 72,908 blocks. The approved limits expose 691 loops. The CLI and both artifact forms agree on the full admission inventory and first unproved backedge at 99 to 98. The checked compiler refused publication. This run collected stream checks only.


For the new two-level release, run [build-and-qualify.sh](../build-and-qualify.sh) with the clean compiler checkout, benchmark checkout, Cargo target and a fresh output directory. The default release path verifies the ported inputs. The earlier parser’s receipts and its original verifier remain available via the `alphabet-witness` mode in [replay-frontiers.sh](../replay-frontiers.sh).
