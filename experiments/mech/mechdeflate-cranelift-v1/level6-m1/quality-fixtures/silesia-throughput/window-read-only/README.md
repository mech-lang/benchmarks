# Level 6 search over prepared windows on the M1

The worker took **3.169 s** for all 12 Silesia files. The paired
libdeflate worker took **1.968 s** and won every file in both orders.
The Mech streams were byte-identical to libdeflate on all 12. The
preceding build took 3.197 s in its own run, and the first build
that matched the corpus size took 4.251 s.
[Preceding worker](../shared-window-tally/README.md) ·
[First size-matched worker](../../large-short-match-quality/README.md)

Mech won **81 of 81 fixtures in both timing orders**. The streams
remained identical to the previous Mech streams. Seventy-four matched
libdeflate, and seven were smaller. All streams inflated to the
original bytes, and the fixture destinations kept their prefixes.
The 11 generated inputs yielded ten byte-identical streams and one
smaller stream. [Results](summary.json) · [Raw timings and checks](observations.json.gz)

The parser prepares the next links before a scan phase. The literal
search reads those links without updating the dictionary. Lookahead
can refill when it crosses a prepared range. The same worker was
used for the fixture and Silesia runs.

## Replay

The measured worker and native object reproduced byte for byte using
the saved bytecode. The build inputs are pinned for the Apple arm64
fixture host.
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
