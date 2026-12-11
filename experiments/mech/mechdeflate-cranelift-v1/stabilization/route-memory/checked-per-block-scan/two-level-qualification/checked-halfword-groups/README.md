# Checked collection update on Apple M1

[Download the combined package](mechdeflate.tar.gz) · [Manifest](manifest.json) · [Verification](verification.json) · [Consumer result](consumer.stdout) · [Benchmark bindings](bindings.json)

The [compiler change](https://github.com/mech-lang/mech/commit/4296bfbdddf007fbf88da9943a9220dc25cff929) reuses the existing proof for unsigned saturating subtraction. After a successful scalar push, groups of 64 halfwords can run in eight vector operations when the source count and current backing permit. The compiler checks the selected memory operands and keeps the original growth, tail and publication paths. A push that keeps its backing also keeps its existing owner reference. Both levels use the same sources, saved configurations and limits as the [preceding library](../standard-winning-encoder-release/README.md).

The relocated static archive has SHA-256 `5e365896df04347fab06124643a6a8c2b83bd909f245c063cf9831fb468a0106`. The tar file was reopened and checked against every package member. The C11 production consumer passed. The linker supplied the macOS platform for both generated objects and reported warnings in the [link log](build/consumer-link.stderr.gz).

## One call per implementation and case

Mech elapsed time divided by libdeflate elapsed time gives the ratio. Lower is faster. Totals sum the individual calls. The first encoder alternated by case without warmups. Mech timing covers the public invocation on a prepared context. The reference interval includes compressor creation, output allocation, prefix copy, compression and compressor release. Input loading, validation and result release are outside the intervals. These observations are diagnostic. Neither level has qualified for the historical win counts in this archive.

| Level | Suite | Elapsed wins | Mech s | libdeflate s | Elapsed ratio | Thread CPU ratio | Prior elapsed ratio | Same bytes as C |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 6 | Fixtures | 57/81 | 0.040259 | 0.069592 | 0.5785× | 0.5636× | 0.8384× | 74/81 |
| 6 | Silesia | 1/12 | 4.532334 | 3.488358 | 1.2993× | 1.5608× | 3.0147× | 12/12 |
| 12 | Fixtures | 55/81 | 0.377703 | 0.511445 | 0.7385× | 0.7385× | 1.1807× | 81/81 |
| 12 | Silesia | 10/12 | 29.720056 | 34.935082 | 0.8507× | 0.8391× | 1.0579× | 12/12 |

The [prior single pass](../standard-winning-encoder-release/single-pass/README.md) ran separately with different system load. It used separate public workers on Level 12 Silesia. The current pass uses a common driver throughout. A concurrent build affected Level 6. On Mozilla the reference consumed 0.768 s of thread CPU over 1.396 s of elapsed time. Mech consumed 1.154 s over 1.208 s. That single elapsed win reverses on CPU time. Level 6 lost all 12 on thread CPU. Cold invocations can dominate the smallest fixtures. No observations were dropped or retried.

All 186 Mech streams matched the frozen outputs and inflated independently. Every reference stream also inflated. Level 6 produced 2,555,263 fixture bytes against 2,555,922 for the reference, with seven smaller streams. The two Level 6 Silesia totals were both 67,509,984 bytes. At Level 12 every stream matched the reference, with 2,505,599 fixture bytes and 64,681,628 Silesia bytes. Totals omit caller prefixes.

[All Level 6 rows](quick6.json) · [All Level 12 rows](quick12.json) · [Totals and losses](totals.json)

## Silesia by file

| File | L6 Mech ms | L6 C ms | L6 elapsed | L6 CPU | L12 Mech ms | L12 C ms | L12 elapsed | L12 CPU |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dickens | 317.38 | 242.23 | 1.310× | 1.392× | 1113.13 | 1460.52 | 0.762× | 0.773× |
| mozilla | 1208.12 | 1396.42 | 0.865× | 1.504× | 5434.07 | 6591.19 | 0.824× | 0.861× |
| mr | 245.39 | 137.32 | 1.787× | 1.800× | 3364.16 | 2436.18 | 1.381× | 1.109× |
| nci | 478.84 | 231.12 | 2.072× | 1.767× | 7827.85 | 9601.72 | 0.815× | 0.816× |
| ooffice | 144.80 | 119.00 | 1.217× | 1.279× | 444.14 | 511.48 | 0.868× | 0.868× |
| osdb | 187.52 | 133.52 | 1.404× | 1.388× | 752.06 | 823.74 | 0.913× | 0.913× |
| reymont | 223.04 | 121.27 | 1.839× | 1.839× | 844.78 | 1159.09 | 0.729× | 0.729× |
| samba | 416.71 | 246.25 | 1.692× | 1.677× | 2853.01 | 3492.17 | 0.817× | 0.817× |
| sao | 250.18 | 161.21 | 1.552× | 1.535× | 367.24 | 391.38 | 0.938× | 0.938× |
| webster | 832.10 | 582.82 | 1.428× | 1.481× | 5339.23 | 6890.68 | 0.775× | 0.775× |
| x-ray | 178.55 | 85.50 | 2.088× | 2.087× | 366.03 | 345.25 | 1.060× | 1.060× |
| xml | 49.72 | 31.68 | 1.569× | 1.569× | 1014.34 | 1231.69 | 0.824× | 0.824× |

## What carried over

The [prior Level 6 winner](../../../../../level6-m1/final-parallel/README.md) used three producer threads above 1 MiB, extra generated kernels and a separately linked adapter. Its build redirected calls at fixed offsets in a particular serial object. The checked library still runs the serial algorithm. The earlier executable remains a diagnostic reference. Its worker and serial-parent hashes were checked against the archived pins. The [path comparison](diagnosis/path-results.json) records one observation per executable on five cases before the collection change. It only checks output lengths. The separate [static audit](diagnosis/carryover.json) compares text ranges before relocation, including alignment bytes, and verifies the saved Level 12 source, all five profile digests and the historical settings delta. The checked Level 12 root occupies 50,948 bytes. The saved tail padding targets 47,328 bytes and the compiler skipped it. There is no attribution of the remaining timing gap to padding.

The [Level 6 probe](diagnosis/level6/probe.json) and [Level 12 probe](diagnosis/level12/probe.json) used diagnostic objects before the combined archive was available. They are separate from the archive results. The source and independently decoded bytecode paths emitted identical object bytes, source revisions, admission inventories and resource records for [Level 6](forms/level6/results.json) and [Level 12](forms/level12/results.json). The package verifier matched the section contents, alignments and relocation records of the diagnostic objects to the packaged ones. The Level 6 symbol rename changes the object digest. The archive has 32 and 8 vector halfword subtractions in the respective objects. The focused runs passed [127 checked-entry](tests/compact-checked_entry.log), [30 invocation](tests/compact_invocation.log) and [31 related](tests/related.log) checks.

## Replay

On the recorded arm64 toolchain, use the [compiler checkout](compiler.revision), the recovered historical fixtures, pinned reference objects, corpus and public drivers from the [two-level recipe](../build-and-qualify.sh). The commands below use the retained archive and do one pass. The reference directory must contain level12-fixture-stage, level12-reference.json, silesia and level6/inputs/reference. The corresponding frozen Level 12 reference metadata is also retained under oracles. Use a fresh output directory.

```sh
shasum -a 256 -c files.sha256
tar -xzf mechdeflate.tar.gz
shasum -a 256 -c archive.sha256
bash relink.sh "$PWD/mechdeflate" "$PWD/oracles" "$REFERENCE" "$PUBLIC_DRIVERS" "$OUT"
```

To build from the release compiler checkout, set the toolchain to nightly-2026-03-03, run the release build below, and pass a fresh package path. The [build script](build/package-cpu.sh) records the shared lexical input used for the observed package. A relocated rebuild may have different path metadata.

```sh
cargo +nightly-2026-03-03 build --release --locked --offline -p mech --no-default-features --features full_compiler,cranelift_build --bin mech
bash libraries/mechdeflate/build-two-level.sh "$CARGO_TARGET_DIR/release/mech" "$FRESH_PACKAGE"
```
