# Level 6 independent suffix addresses on Apple M1

Mech took **2.873 s** on Silesia and libdeflate
took **1.874 s**. Mech's totals were
2.873 s forward and 2.873 s in reverse.
All 12 files produced byte-identical streams totaling **67,509,984 bytes**.
Libdeflate won all 12 Silesia timings in both orders.
[Timings and sizes](summary.json) · [Raw observations](observations.json.gz)

In the paired comparison, this worker took 2.872 s, the previous
size-qualified worker took 2.879 s, and libdeflate took 1.875 s.
The change forms both read offsets from the predecessor
distance, allowing their calculations to proceed independently.
[Matched run](../search-diagnostics/README.md#packed-predecessor-links-and-suffix-addresses)

Mech won **81 of 81 fixtures** in both timing orders. It reproduced
all 81 streams of the preceding Mech build, with 74 identical to
libdeflate and seven smaller. The verifier independently inflated
every stream and checked the destination prefixes.
[Fixture results](summary.json)

The replay reproduced the canonical program, native object, and
linked worker byte for byte. [Build identities](build-pins.json)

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
