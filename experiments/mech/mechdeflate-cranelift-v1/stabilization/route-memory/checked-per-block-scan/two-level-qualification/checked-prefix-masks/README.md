# Checked prefix masks and fixed table replay on Apple M1

[Combined release package](mechdeflate.tar.gz) · [Manifest](manifest.json) · [Verification](verification.json) · [C11 result](consumer.stdout) · [Build and benchmark identities](bindings.json)

This package includes [bounded fixed transform reuse](../checked-fixed-replay/README.md) and [complementary prefix masks](https://github.com/mech-lang/mech/commit/14284ebc0c8b9117a708b846436685061f83d6ee). The compiler applies the shift identity to ordinary word operations in the checked entry and phase functions. The existing bytecode and the finite admission policy are unchanged.

The [packaged object comparison](diagnosis/masks.json) found four additional AArch64 BIC instructions in Level 6. The four immediate loads of 56 were replaced by four loads of −256. The compiler reports two sites each in the root and the vector phase. The [comparison script](diagnosis/compare-masks.py) also verifies the masks across all byte shift residues and unsigned boundary values. The Level 12 program object matches the [preceding package](../checked-work-sums/README.md) byte for byte. Both levels link the updated checked runtime.

The relocated static archive has SHA-256 `b6ee86b72806d28331a183b4c4ecf3bcc7b8301030e62658de1bb262ed877e3a`. Every file in the compressed package was compared with the verified build. The production C11 consumer passed. The [linker log](build/consumer-link.stderr.gz) records platform metadata warnings for the generated objects.

## One call per implementation and case

Mech elapsed time divided by libdeflate elapsed time gives the ratio. Lower is faster. Totals sum the individual calls. The first encoder alternated by case without warmups. Mech timing covers the public invocation on a prepared context. The reference interval includes compressor creation, output allocation, prefix copy, compression and compressor release. Input loading, validation and result release are outside the intervals. These observations are diagnostic. Neither level has qualified for the historical win counts in this archive.

| Level | Suite | Elapsed wins | Mech s | libdeflate s | Elapsed ratio | Thread CPU ratio | Prior elapsed ratio | Same bytes as C |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 6 | Fixtures | 64/81 | 0.038955 | 0.057676 | 0.6754× | 0.6757× | 0.6897× | 74/81 |
| 6 | Silesia | 0/12 | 2.975938 | 1.891779 | 1.5731× | 1.5729× | 1.5754× | 12/12 |
| 12 | Fixtures | 67/81 | 0.351273 | 0.487744 | 0.7202× | 0.7202× | 0.7214× | 81/81 |
| 12 | Silesia | 10/12 | 29.462472 | 35.845298 | 0.8219× | 0.8313× | 0.8831× | 12/12 |

The prior columns use the single call per case from the previous release. Both builds use the same serial encoder for large Level 6 inputs. The [historical dispatch audit](../checked-window-products/diagnosis/dispatch.json) shows that the former worker used three producers for those inputs. A different build and a single measurement cannot establish a stable speed difference. The first case at each level also includes the first use of the encoder in that process.

All 186 Mech streams matched the frozen outputs and inflated independently. Every reference stream also inflated. Level 6 produced 2,555,263 fixture bytes against 2,555,922 for the reference, with seven smaller streams. The two Level 6 Silesia totals were both 67,509,984 bytes. At Level 12 every stream matched the reference, with 2,505,599 fixture bytes and 64,681,628 Silesia bytes. Totals omit caller prefixes.

[All Level 6 rows](quick6.json) · [All Level 12 rows](quick12.json) · [Totals and losses](totals.json)

## Silesia by file

| File | L6 Mech ms | L6 C ms | L6 elapsed | L6 CPU | L12 Mech ms | L12 C ms | L12 elapsed | L12 CPU |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dickens | 203.87 | 141.49 | 1.441× | 1.441× | 1067.17 | 1324.59 | 0.806× | 0.806× |
| mozilla | 744.64 | 474.16 | 1.570× | 1.570× | 5658.54 | 6292.75 | 0.899× | 0.899× |
| mr | 192.88 | 101.38 | 1.903× | 1.903× | 2736.93 | 2515.67 | 1.088× | 1.064× |
| nci | 257.93 | 149.00 | 1.731× | 1.731× | 8042.94 | 9548.17 | 0.842× | 0.843× |
| ooffice | 107.96 | 72.52 | 1.489× | 1.489× | 459.73 | 529.14 | 0.869× | 0.869× |
| osdb | 115.17 | 78.30 | 1.471× | 1.471× | 762.75 | 852.66 | 0.895× | 0.895× |
| reymont | 134.68 | 81.64 | 1.650× | 1.650× | 870.77 | 1184.17 | 0.735× | 0.735× |
| samba | 254.95 | 163.41 | 1.560× | 1.560× | 2851.34 | 3617.60 | 0.788× | 0.788× |
| sao | 148.46 | 103.51 | 1.434× | 1.434× | 366.95 | 385.54 | 0.952× | 0.952× |
| webster | 617.29 | 417.54 | 1.478× | 1.478× | 5264.53 | 8010.75 | 0.657× | 0.699× |
| x-ray | 151.78 | 79.31 | 1.914× | 1.914× | 370.89 | 345.28 | 1.074× | 1.074× |
| xml | 46.32 | 29.52 | 1.569× | 1.568× | 1009.94 | 1238.98 | 0.815× | 0.815× |

## Build checks

Source and independently decoded bytecode emitted identical object bytes, revisions, inventories and checked resources for [Level 6](forms/level6/results.json) and [Level 12](forms/level12/results.json). Both bytecode hashes match the preceding build. The verifier compared the sections, alignments and relocations of the diagnostic and packaged objects. The Level 6 link symbol rename changes the object digest.

| Level | Code bytes | Stack bytes | Work policy | Work nodes |
| --- | ---: | ---: | ---: | ---: |
| 6 | 668,416 | 16,976 | 9 | 609 |
| 12 | 67,120 | 11,536 | 9 | 147 |

The 212 distinct focused tests include [33 invocation checks](tests/compact_invocation.log), [two prefix mask checks](tests/prefix_masks.log), [45 runtime tests](tests/compact_runtime.log), [127 checked-entry tests](tests/compact-checked_entry.log), [two sliding product checks](tests/sliding_products.log) and [three collection vector tests](tests/word_collection_vectors.log).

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

To compare the emitted AArch64 objects, extract the previous and current packages in separate directories. Run the following from this evidence directory.

```sh
python3 -B diagnosis/compare-masks.py "$PREVIOUS_PACKAGE" "$CURRENT_PACKAGE" "$OUT/masks.json"
```
