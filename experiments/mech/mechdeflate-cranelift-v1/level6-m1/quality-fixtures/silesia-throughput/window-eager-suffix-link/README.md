# Level 6 suffix search on Apple M1

Mech took **2.947 s** across the 12 Silesia files and libdeflate took
**1.896 s**. The Mech totals were 2.931 s forward and 2.963 s in reverse.
Libdeflate won every file in both orders. The workers produced identical
streams on all 12 files, for a total of **67,509,984 bytes**.
[Per-file timings and sizes](summary.json) · [Raw timings and checks](observations.json.gz)

In a separate run with both Mech workers and libdeflate in the same
measurement blocks, this worker took 3.016 s, the previous worker
took 3.039 s, and libdeflate took 1.948 s. This worker used 0.77%
less time than the previous worker across the corpus.
[Matched run](../search-diagnostics/window-screen-summary.json)

Mech won **81 of 81 fixtures** in both orders and reproduced all
81 previous Mech streams. It matched libdeflate on 74 fixtures and
produced smaller streams on seven. Ten of the eleven generated cases
matched libdeflate byte for byte, and the final case was five bytes
smaller. The verifier inflated the streams and checked the
destination prefixes. [Fixture results](summary.json)

The suffix walk reads the next predecessor link before testing the
current suffix. The search still uses the same candidate order and
depth. The native object and worker reproduced byte for byte from
the recorded canonical program and compiler settings.
[Previous worker](../window-captured-admission/README.md) · [Build identities](build-pins.json)

```sh
gzip -dc program.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
clang -arch arm64 -mmacosx-version-min=15.0 -Wl,-dead_strip \
  fixture-host.o fixture-mech.a artifact/program.o mimalloc-2.1.7.o -o worker
```

[Fixture host and inputs](../../../fixture-parity/README.md) ·
[Source](source.mec.gz) · [Canonical bytecode](program.mecb.gz) ·
[Compiler settings](compiler.mcfg)
