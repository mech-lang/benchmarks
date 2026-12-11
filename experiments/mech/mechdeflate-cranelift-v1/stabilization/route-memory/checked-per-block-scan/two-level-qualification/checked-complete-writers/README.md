# Complete checked window fills on Apple M1

[Combined release package](mechdeflate.tar.gz) · [Manifest](manifest.json) · [Verification](verification.json) · [C11 result](consumer.stdout) · [Build and benchmark identities](bindings.json)

The [compiler change](https://github.com/mech-lang/mech/commit/5e5b90fd5b0b5daf9e94e8dbeb0ac0e5f579275d) selects a complete private writer when the surrounding phase can return to the caller before writing and the inner phase covers its writes. This keeps the aligned fill available after a table rebase. [All three Level 6 sites](diagnosis/selection.json) now select a complete 16 KiB fill. Each retains two grouped hash operations. The checked admission inventory is unchanged. Function bodies total 667,244 bytes, down from 668,416 bytes in the [preceding archive](../checked-prefix-masks/README.md). The Level 12 diagnostic object is unchanged.

## Independent worker check

The [worker replay](diagnosis/worker/replay.sh) uses the first complete fill from the Mech compiler in all three workers. The [inspection build](diagnosis/worker/inspect-full-fill.py) exported the optimized function and reproduced the exact Level 6 diagnostic object. The [emitter](diagnosis/worker/main.rs) verifies the leaf signature, checks the absence of calls and compiles the retained [Cranelift IR](diagnosis/worker/fill.clif.gz) with the vendored backend. The historical fill remains in the independent oracle. The worker uses the previously recovered rebase and candidate search functions. See [identities](diagnosis/worker/identities.json) and the [inspection log](diagnosis/worker/inspection.log.gz).

All [12,906 pages](diagnosis/worker/all-pages.log) matched the [original scheduler](../checked-window-producers/README.md). The [independent reader](../checked-window-reader/README.md) verified [the search and token results](diagnosis/worker/totals.json) across 11,912 prepared pages, including 40,245,525 primary and 14,135,154 lazy queries. Another 994 pages took the serial path. These workers run only in the separate diagnostic. The public archive below still runs the Level 6 search serially.

An [earlier placement trial](diagnosis/probe6.json) linked the same emitted Level 6 object to a previous single-level host using [this diagnostic command](diagnosis/link-current-probe.sh). Its 93 output hashes match this release. The trial won 58/81 fixture cases at 0.6471× aggregate time and 0/12 Silesia cases at 1.5661×. Its [link map](diagnosis/link.map.gz) and [identities](diagnosis/identities.sha256) are retained separately from the public measurements.

## Public library

The relocated static archive has SHA-256 `7f077122b382f4446f1bd9fa079940e01ae721082609769fe50dc0411360961a`. Every file in the compressed package was compared with the verified build. The production C11 consumer passed. The [linker log](build/consumer-link.stderr.gz) records platform metadata warnings for the generated objects.

## One call per implementation and case

Mech elapsed time divided by libdeflate elapsed time gives the ratio. Lower is faster. Totals sum the individual calls. The first encoder alternated by case without warmups. Mech timing covers the public invocation on a prepared context. The reference interval includes compressor creation, output allocation, prefix copy, compression and compressor release. Input loading, validation and result release are outside the intervals. These observations are diagnostic. Neither level has qualified for the historical win counts in this archive.

| Level | Suite | Elapsed wins | Mech s | libdeflate s | Elapsed ratio | Thread CPU ratio | Prior elapsed ratio | Same bytes as C |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 6 | Fixtures | 60/81 | 0.040289 | 0.057908 | 0.6957× | 0.6957× | 0.6754× | 74/81 |
| 6 | Silesia | 0/12 | 2.950889 | 1.882685 | 1.5674× | 1.5672× | 1.5731× | 12/12 |
| 12 | Fixtures | 65/81 | 0.349939 | 0.487826 | 0.7173× | 0.7174× | 0.7202× | 81/81 |
| 12 | Silesia | 11/12 | 28.212886 | 33.547077 | 0.8410× | 0.8408× | 0.8219× | 12/12 |

The prior columns use the single call per case from the previous release. Both builds use the same serial encoder for large Level 6 inputs. The [historical dispatch audit](../checked-window-products/diagnosis/dispatch.json) shows that the former worker used three producers for those inputs. A different build and a single measurement cannot establish a stable speed difference. The first case at each level also includes the first use of the encoder in that process.

All 186 Mech streams matched the frozen outputs and inflated independently. Every reference stream also inflated. Level 6 produced 2,555,263 fixture bytes against 2,555,922 for the reference, with seven smaller streams. The two Level 6 Silesia totals were both 67,509,984 bytes. At Level 12 every stream matched the reference, with 2,505,599 fixture bytes and 64,681,628 Silesia bytes. Totals omit caller prefixes.

[All Level 6 rows](quick6.json) · [All Level 12 rows](quick12.json) · [Totals and losses](totals.json)

## Silesia by file

| File | L6 Mech ms | L6 C ms | L6 elapsed | L6 CPU | L12 Mech ms | L12 C ms | L12 elapsed | L12 CPU |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dickens | 203.12 | 141.01 | 1.440× | 1.440× | 1052.87 | 1322.69 | 0.796× | 0.796× |
| mozilla | 738.97 | 465.92 | 1.586× | 1.586× | 5302.78 | 6079.39 | 0.872× | 0.872× |
| mr | 191.91 | 100.50 | 1.910× | 1.909× | 2257.03 | 2277.54 | 0.991× | 0.991× |
| nci | 253.48 | 148.73 | 1.704× | 1.704× | 7751.54 | 9106.76 | 0.851× | 0.851× |
| ooffice | 107.26 | 72.13 | 1.487× | 1.487× | 443.58 | 511.53 | 0.867× | 0.867× |
| osdb | 113.65 | 77.99 | 1.457× | 1.457× | 735.46 | 824.88 | 0.892× | 0.892× |
| reymont | 133.85 | 81.37 | 1.645× | 1.645× | 836.67 | 1145.24 | 0.731× | 0.731× |
| samba | 259.89 | 163.42 | 1.590× | 1.589× | 2850.08 | 3480.59 | 0.819× | 0.819× |
| sao | 148.21 | 102.98 | 1.439× | 1.439× | 367.06 | 384.82 | 0.954× | 0.954× |
| webster | 603.87 | 420.43 | 1.436× | 1.436× | 5253.71 | 6848.30 | 0.767× | 0.767× |
| x-ray | 151.46 | 78.75 | 1.923× | 1.923× | 366.57 | 346.08 | 1.059× | 1.059× |
| xml | 45.21 | 29.45 | 1.535× | 1.535× | 995.54 | 1219.26 | 0.817× | 0.817× |

## Build checks

Source and independently decoded bytecode emitted identical object bytes, revisions, inventories and checked resources for [Level 6](forms/level6/results.json) and [Level 12](forms/level12/results.json). Both bytecode hashes match the preceding build. The verifier compared the sections, alignments and relocations of the diagnostic and packaged objects. The Level 6 link symbol rename changes the object digest.

| Level | Code bytes | Stack bytes | Work policy | Work nodes |
| --- | ---: | ---: | ---: | ---: |
| 6 | 667,244 | 16,720 | 9 | 609 |
| 12 | 67,120 | 11,536 | 9 | 147 |

The 218 distinct focused tests include [six private phase checks](tests/phases-private-tests.log), [33 invocation checks](tests/compact_invocation.log), [two prefix mask checks](tests/prefix_masks.log), [45 runtime tests](tests/compact_runtime.log), [127 checked-entry tests](tests/compact-checked_entry.log), [two sliding product checks](tests/sliding_products.log) and [three collection vector tests](tests/word_collection_vectors.log).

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

To compare the compiler selections, run the following from this directory with an existing output directory.

```sh
python3 -B diagnosis/check-writers.py ../checked-prefix-masks/forms/level6 forms/level6 "$OUT/selection.json"
```

To replay the independent worker comparison, supply the compiler revision, the historical [producer inputs](../checked-window-producers/README.md), an unpacked Silesia directory and a new absolute output path. The underlying inspection script records the original local build layout. The replay uses the saved function and does not require that layout.

```sh
cd diagnosis/worker
bash replay.sh "$COMPILER" "$ARCHIVED_TAR" "$CORPUS" "$FRESH_WORKER_PATH"
```
