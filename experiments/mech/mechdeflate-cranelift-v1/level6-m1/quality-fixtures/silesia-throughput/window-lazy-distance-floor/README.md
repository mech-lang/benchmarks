# Level 6 lookahead distance bounds on Apple M1

Mech took **2.877 s** across the 12 Silesia files and
libdeflate took **1.874 s**. Mech's totals were
2.877 s forward and 2.878 s in reverse. Libdeflate
won all 12 timings in both orders. The two workers produced the
same compressed streams on all 12 files, totaling **67,509,984 bytes**.
[Per-file timings and sizes](summary.json) · [Raw observations](observations.json.gz)

The three-worker screen measured **2.880 s** for this build,
**2.909 s** for the preceding size-matched worker, and **1.875 s**
for libdeflate. The candidate saved 30.6 ms forward and 29.2 ms in reverse.
[Matched runs and reference census](../search-diagnostics/README.md#suffix-bounds-for-lookahead)

Mech won **81 of 81 fixtures** in both timing orders. All 81 streams
reproduced the preceding Mech build, with 74 identical to libdeflate
and seven smaller. The verifier inflated every stream independently
and checked destination prefixes. [Fixture results](summary.json)

The encoder skips lookahead when the requisite four-byte suffix
has no live predecessor. It uses the closest possible suffix distance
to raise the minimum lookahead length while preserving the lazy-match
score and the original early-exit length. The replay reproduced the
canonical program, native object, and linked worker byte for byte.
[Build identities](build-pins.json)

## Rebuild

```sh
gzip -dc program.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
clang -arch arm64 -mmacosx-version-min=15.0 -Wl,-dead_strip \
  fixture-host.o fixture-mech.a artifact/program.o mimalloc-2.1.7.o -o worker
```

[Fixture host and inputs](../../../fixture-parity/README.md) ·
[Source](source.mec.gz) · [Canonical program](program.mecb.gz) ·
[Compiler settings](compiler.mcfg)
