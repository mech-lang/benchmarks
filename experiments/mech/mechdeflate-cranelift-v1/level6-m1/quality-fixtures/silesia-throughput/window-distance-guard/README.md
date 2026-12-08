# Level 6 predecessor distance guard on Apple M1

Mech took **2.844 s** across Silesia. Libdeflate took
**1.874 s** and won all 12 file timings. Mech reproduced
all 12 libdeflate streams byte for byte, totaling **67,509,984 bytes**.
The size-matched worker remains 1.775 s above
the 1.069 s target. [Per-file times and sizes](summary.json)

Mech won **81 of 81 fixtures** in both traversal orders and reproduced
every stream from the preceding Mech build. Seventy-four streams matched
libdeflate and seven were smaller. The 128 KiB natural fixture was closest
at 0.88%
less time in the forward order. Independent zlib inflation verified each
input and the host verified its destination prefix.
[Raw timings and verification](observations.json.gz)

The predecessor walk carries the accumulated distance and checks the window
limit at the start of each visit. That removes the zero-sentinel conversion
between visits. In the paired run this worker took 2.844 s
and the previous worker took 2.873 s.
[Paired runs](../search-diagnostics/suffix-read-screens-summary.json)

The replay reproduced the canonical program, native object, compiler
settings and linked worker byte for byte. [Build identities](build-pins.json)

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
