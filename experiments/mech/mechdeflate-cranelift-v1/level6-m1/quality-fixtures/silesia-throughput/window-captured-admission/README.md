# Level 6 match admission on Apple M1

Mech took **2.962 s** across the 12 Silesia files and libdeflate took
**1.892 s**. Mech took 2.936 s forward and 2.987 s in reverse.
Libdeflate won all 12 files in both orders. Every file matched
libdeflate byte for byte, for a total of **67,509,984 bytes**.
[Per-file timings and sizes](summary.json) · [Raw timings and checks](observations.json.gz)

In a separate run with both Mech workers and libdeflate in the same
measurement blocks, the corpus totals were 2.987 s for this worker,
3.025 s for the previous worker, and 1.906 s for libdeflate.
This worker used 1.25% less time than the previous worker across
the corpus. [Matched run](../search-diagnostics/window-screen-summary.json)

The same worker won **81 of 81 fixtures** in both orders. It
reproduced all 81 previous Mech streams, with 74 byte-identical
and seven smaller compared with libdeflate. The closest fixture
was prefix-natural-1048576 at 0.991× libdeflate's
time forward and 0.985× in reverse. Ten of eleven generated cases
matched libdeflate byte for byte and the remaining case was five
bytes smaller. The verification inflated each stream and checked
the destination prefix.
[Fixture timings and checks](observations.json.gz)

A live four-byte match requires a live three-byte match. On probe
paths that read the three-byte index, the worker can use that
distance to decide whether to read the query word. The position-zero
seed follows the existing lookup rule.
The same compiler and profile reproduced the canonical bytecode,
native object, and worker byte for byte.
[Previous worker](../window-captured-prefix/README.md) · [Build identities](build-pins.json)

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
