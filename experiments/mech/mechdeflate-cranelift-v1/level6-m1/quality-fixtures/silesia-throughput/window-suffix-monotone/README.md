# Level 6 suffix bounds proof on Apple M1

Mech took **2.833 s** across Silesia and pinned libdeflate
took **1.874 s**. All 12 streams matched libdeflate
byte for byte, totaling **67,509,984 bytes**. The build is
1.764 s above the 1.069 s target.
[Per-file times and sizes](summary.json)

Mech won **81 of 81 fixtures** in both traversal orders and reproduced
all 81 incumbent streams. Seventy-four streams matched libdeflate
and seven were smaller. The closest result was `prefix-natural-1048576` at
1.25% less time in its closer order.
[Raw timings and correctness checks](observations.json.gz)

The compiler proves that a non-wrapping unsigned subtraction cannot
exceed its base. It reuses the query's selected bound for the derived
suffix address. The focused tests cover non-wrapping arithmetic,
current bounds, and alternate entry paths.
[Compiler patch](monotone-window.patch) · [Tests](check-guards.rs.in)

The matched build driver uses the frozen canonical bytecode and saved
compiler settings. Run `build-gpu.py` with the recorded release dependency
directory and the patched GPU compiler source, then link `emit.rs` against
that archive and its matching Mech dependencies. Pass the resulting
driver to `emit.py` with the unpacked canonical program and settings.
The replay reproduced the native object and linked worker byte for byte.
[Build identities](build-pins.json) · [Driver](emit.rs) · [Compiler build](build-gpu.py) · [Artifact emission](emit.py)

[Source fragment](source.mec.gz) · [Canonical program](program.mecb.gz) ·
[Compiler settings](compiler.mcfg) ·
[Matched compiler and source trials](../search-diagnostics/monotone-window-summary.json)

## Rebuild from the measured GPU compiler source

Run from this evidence directory with the recorded release dependencies
and fixture host link inputs.

```sh
tar -xzf gpu-source.tar.gz
release=/path/to/pinned/target/release
deps="$release/deps"
python3 -B build-gpu.py "$release" --source src --output libmech_gpu_monotone.rlib
rustc --edition=2024 -C debuginfo=0 -L "dependency=$deps" \
  --extern mech_gpu=libmech_gpu_monotone.rlib \
  --extern "mech_engine=$deps/libmech_engine-6c8f092ae7b2892c.rlib" \
  --extern "mech_stdlib=$deps/libmech_stdlib-2aeb94014faf981f.rlib" \
  emit.rs -o emit-monotone
gzip -dc program.mecb.gz > program.mecb
python3 -B emit.py . artifact --driver ./emit-monotone
clang -arch arm64 -mmacosx-version-min=15.0 -Wl,-dead_strip \
  fixture-host.o fixture-mech.a artifact/program.o mimalloc-2.1.7.o -o worker
```

[GPU compiler source snapshot](gpu-source.tar.gz) ·
[Fixture host and inputs](../../../fixture-parity/README.md)
