# Level 6 search with fixed read-only views on Apple M1

The worker took **2.975 s** across the 12 Silesia files. The paired
libdeflate worker took **1.874 s** and won all 12 files in both
orders. Mech produced **67,509,984 bytes**, matching libdeflate
byte for byte on each file. The first size-matched build took
4.251 s in its own run. [First size-matched build](../../large-short-match-quality/README.md)

Mech won **81 of 81 fixtures** in both orders with the same worker.
All 81 streams matched the previous Mech streams. Seventy-four
were byte-identical to libdeflate and seven were smaller. Each
stream inflated to the original input and preserved the destination
prefix. Ten of eleven generated regression cases matched libdeflate
byte for byte and the remaining case was five bytes smaller.
[Per-file and per-fixture results](summary.json) · [Raw timings and checks](observations.json.gz)

The prefix and suffix walks hold the source and predecessor rows
fixed while advancing the distance and remaining search depth.
The native object and worker reproduced byte for byte from the
recorded canonical program and compiler settings.
[Build identities](build-pins.json) · [Fixture host and inputs](../../../fixture-parity/README.md)

```sh
gzip -dc program.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
clang -arch arm64 -mmacosx-version-min=15.0 -Wl,-dead_strip \
  fixture-host.o fixture-mech.a artifact/program.o mimalloc-2.1.7.o -o worker
```

[Source](source.mec.gz) · [Canonical bytecode](program.mecb.gz) ·
[Compiler settings](compiler.mcfg)
