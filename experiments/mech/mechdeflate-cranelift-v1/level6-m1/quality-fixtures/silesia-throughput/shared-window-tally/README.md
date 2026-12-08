# Level 6 bounded match distances on the M1

The Cranelift worker compressed Silesia in **3.197 s**, down 24.8% from
the prior size-matched worker's 4.251 s. In the paired run, libdeflate
took **1.925 s**. All 12 streams were byte-identical to libdeflate,
and Mech won 0 of 12 on time in both orders. The target time is
1.068877 s, the sum of the per-file means of the two medians from the
earlier speed build.
[Prior size-matched build](../../large-short-match-quality/README.md) ·
[Speed target](../../../silesia-holdout-7/README.md)

This worker won **81 of 81 fixtures in both timing orders**. It
reproduced the prior Mech streams, 74 of which match libdeflate and
seven of which are smaller. All streams independently inflated to the
original inputs. The fixture destinations also retained their prefixes.
Ten of 11 generated streams were byte-identical to libdeflate and the
other was five bytes smaller. [Summary](summary.json) ·
[Timing blocks and compression checks](observations.json.gz)

The encoder prepares 16 KiB of predecessor distances at a time and
keeps the previous 32 KiB addressable across each refill. It uses two
fixed 192 KiB rows for those distances and the hash heads. The lazy
parser counts literals as it visits them and loops over several matches
between its block split checks. The stored-island route shares the
reference entry for its compressed prefix.

## Replay

Rebuilding saved canonical bytecode reproduced the native object and
the linked worker byte for byte. Use the pinned compiler, worker link
inputs and profile. [Build identities](build-pins.json) ·
[Input and worker preparation](../../../fixture-parity/README.md)

```sh
gzip -dc program.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
clang -arch arm64 -mmacosx-version-min=15.0 -Wl,-dead_strip \
  fixture-host.o fixture-mech.a artifact/program.o mimalloc-2.1.7.o -o worker
```

[Source](source.mec.gz) · [Canonical bytecode](program.mecb.gz) ·
[Compiler settings](compiler.mcfg)
