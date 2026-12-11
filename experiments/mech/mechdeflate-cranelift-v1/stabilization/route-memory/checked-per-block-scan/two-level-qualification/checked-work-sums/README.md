# Checked work evaluation and private scratch on Apple M1

[Combined release package](mechdeflate.tar.gz) · [Manifest](manifest.json) · [Verification](verification.json) · [C11 result](consumer.stdout) · [Build and benchmark identities](bindings.json)

This combined package includes the [private table allocation change](../checked-private-pages/README.md) and [simplification of checked work expressions](https://github.com/mech-lang/mech/commit/740323aaade6e2d2bf17a4e3838c8a1041f57cc2). The compiler groups positive multiples of the same work term and pulls common sums out of maxima. Opaque operations preserve both of their checked operands. A reduced expression is used only when it saves evaluation work. The incoming 2,048-node limit still applies.

The [comparison of the emitted contracts](diagnosis/sum-check.json) found the same executable text and selected work at each level as the [prior release](../checked-window-products/README.md). The only change to the fixed work charge is 64 per removed evaluation node. At each level, the [independent evaluator](diagnosis/check-sum-work.py) checked all 93 benchmark input and prefix lengths, 625 boundary pairs and 1,536 deterministic pairs. Both versions returned the same dynamic charge or both rejected overflow on every pair.

| Level | Old nodes | New nodes | Fixed charge removed | Dynamic comparisons | Both refused overflow |
| --- | ---: | ---: | ---: | ---: | ---: |
| 6 | 1,102 | 609 | 31,552 | 2,254 | 1,234 |
| 12 | 1,219 | 147 | 68,608 | 2,254 | 1,228 |

The relocated static archive has SHA-256 `13b206eab891720ae08364d97696cbbb883b0cbc981b7cc0e57786b3b0c79f52`. Every file in the compressed package was compared with the verified build. The production C11 consumer passed. The [linker log](build/consumer-link.stderr.gz) records platform metadata warnings for the generated objects.

## One call per implementation and case

Mech elapsed time divided by libdeflate elapsed time gives the ratio. Lower is faster. Totals sum the individual calls. The first encoder alternated by case without warmups. Mech timing covers the public invocation on a prepared context. The reference interval includes compressor creation, output allocation, prefix copy, compression and compressor release. Input loading, validation and result release are outside the intervals. These observations are diagnostic. Neither level has qualified for the historical win counts in this archive.

| Level | Suite | Elapsed wins | Mech s | libdeflate s | Elapsed ratio | Thread CPU ratio | Prior elapsed ratio | Same bytes as C |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 6 | Fixtures | 63/81 | 0.039468 | 0.057222 | 0.6897× | 0.6901× | 0.6090× | 74/81 |
| 6 | Silesia | 0/12 | 2.996871 | 1.902302 | 1.5754× | 1.5752× | 1.5741× | 12/12 |
| 12 | Fixtures | 65/81 | 0.351880 | 0.487769 | 0.7214× | 0.7214× | 0.7239× | 81/81 |
| 12 | Silesia | 10/12 | 30.434164 | 34.464322 | 0.8831× | 0.8643× | 0.7804× | 12/12 |

The prior columns use the single call per case from the previous release. Both builds use the same serial encoder for large Level 6 inputs. The [historical dispatch audit](../checked-window-products/diagnosis/dispatch.json) shows that the former worker used three producers for those inputs. A different build and a single measurement cannot establish a stable speed difference. The first case at each level also includes the first use of the encoder in that process.

All 186 Mech streams matched the frozen outputs and inflated independently. Every reference stream also inflated. Level 6 produced 2,555,263 fixture bytes against 2,555,922 for the reference, with seven smaller streams. The two Level 6 Silesia totals were both 67,509,984 bytes. At Level 12 every stream matched the reference, with 2,505,599 fixture bytes and 64,681,628 Silesia bytes. Totals omit caller prefixes.

[All Level 6 rows](quick6.json) · [All Level 12 rows](quick12.json) · [Totals and losses](totals.json)

## Silesia by file

| File | L6 Mech ms | L6 C ms | L6 elapsed | L6 CPU | L12 Mech ms | L12 C ms | L12 elapsed | L12 CPU |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dickens | 204.24 | 141.45 | 1.444× | 1.444× | 1054.75 | 1325.38 | 0.796× | 0.796× |
| mozilla | 750.89 | 476.75 | 1.575× | 1.575× | 5508.55 | 6399.05 | 0.861× | 0.865× |
| mr | 192.97 | 100.53 | 1.919× | 1.919× | 2336.42 | 2343.52 | 0.997× | 0.997× |
| nci | 264.97 | 150.39 | 1.762× | 1.761× | 7864.60 | 9603.14 | 0.819× | 0.821× |
| ooffice | 107.85 | 72.69 | 1.484× | 1.484× | 445.04 | 510.83 | 0.871× | 0.871× |
| osdb | 114.96 | 78.42 | 1.466× | 1.466× | 743.87 | 823.77 | 0.903× | 0.903× |
| reymont | 138.53 | 83.33 | 1.662× | 1.662× | 835.15 | 1143.97 | 0.730× | 0.730× |
| samba | 255.70 | 165.42 | 1.546× | 1.546× | 2852.48 | 3529.05 | 0.808× | 0.808× |
| sao | 148.63 | 103.63 | 1.434× | 1.434× | 367.44 | 384.85 | 0.955× | 0.955× |
| webster | 616.66 | 419.20 | 1.471× | 1.471× | 7060.81 | 6837.73 | 1.033× | 0.932× |
| x-ray | 155.19 | 80.94 | 1.917× | 1.917× | 365.49 | 344.60 | 1.061× | 1.061× |
| xml | 46.28 | 29.55 | 1.566× | 1.566× | 999.59 | 1218.43 | 0.820× | 0.820× |

## Build checks

Source and independently decoded bytecode emitted identical object bytes, revisions, inventories and checked resources for [Level 6](forms/level6/results.json) and [Level 12](forms/level12/results.json). Both bytecode hashes match the preceding build. The verifier compared the sections, alignments and relocations of the diagnostic and packaged objects. The Level 6 link symbol rename changes the object digest.

| Level | Code bytes | Stack bytes | Work policy | Work nodes |
| --- | ---: | ---: | ---: | ---: |
| 6 | 668,748 | 16,992 | 9 | 609 |
| 12 | 67,120 | 11,536 | 9 | 147 |

The 208 distinct focused tests include [33 invocation checks, including three new arithmetic tests](tests/compact_invocation.log), [43 runtime tests](tests/compact_runtime.log), [127 checked-entry tests](tests/compact-checked_entry.log), [two sliding product checks](tests/sliding_products.log) and [three collection vector tests](tests/word_collection_vectors.log).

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
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-$PWD/target}"
export RUSTUP_TOOLCHAIN=nightly-2026-03-03
cargo +nightly-2026-03-03 build --release --locked --offline -p mech --no-default-features --features full_compiler,cranelift_build --bin mech
bash libraries/mechdeflate/build-two-level.sh "$CARGO_TARGET_DIR/release/mech" "$FRESH_PACKAGE"
```

To compare work contracts independently, extract the previous and current packages in separate directories and run the following command. When given the current package it reads the packaged objects directly. The saved comparison used the source compilation objects. The Level 6 library object has namespaced symbols. Its sections and relocations match the source compilation.

```sh
python3 -B diagnosis/check-sum-work.py "$PREVIOUS_PACKAGE" "$CURRENT_PACKAGE" "$REFERENCE" "$OUT/sum-check.json"
```
