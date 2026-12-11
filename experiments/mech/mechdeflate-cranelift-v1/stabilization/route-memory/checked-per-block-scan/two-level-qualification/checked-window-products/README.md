# Checked Level 6 window hashing on Apple M1

[Combined release package](mechdeflate.tar.gz) · [Manifest](manifest.json) · [Verification](verification.json) · [C11 result](consumer.stdout) · [Build and benchmark identities](bindings.json)

The [compiler update](https://github.com/mech-lang/mech/commit/a710787a186a6d3240d264bb1f13ee4378bb7dca) carries the four sliding hash calculations from the historical refill into ordinary checked Cranelift code generation. Both encoders keep their [existing sources, saved configurations and limits](../checked-halfword-groups/README.md). The checked library continues to run Level 6 serially. Neither level has established the historical win counts with this archive.

The [machine code comparison](diagnosis/products.json) found nine groups in six Level 6 functions. Across these functions, 36 scalar multiply instructions became nine four-lane multiplies. This is a static count. The original memory guards and ordered updates remain in place so a later key can still observe a collision with an earlier one. The Level 12 object is byte-identical to the preceding build.

## What the historic worker ran

The [winning fixture worker](../../../../../level6-m1/final-parallel/README.md) had two paths. The [dispatch audit](diagnosis/dispatch.json) checks the wrapper, build flags, host and library hashes, fixture prefixes, capacities, input sizes and digests. It reconstructs the default dispatch decision for each case.

| Inputs | Winning Level 6 implementation | Current library |
| --- | --- | --- |
| All 81 fixtures, at most 1,048,576 bytes | Frozen serial library selected before timing | Checked serial encoder |
| All 12 Silesia files, at least 5,345,280 bytes | Three producers preparing work for one serial consumer | Checked serial encoder |

The serial parent used the [inverted-mask variant](../../../../../level6-m1/quality-fixtures/silesia-throughput/search-diagnostics/retained-match-search/README.md). The audit checked the 117,880-byte parser region against the archived recipe and verified the 12 changed instruction words at both variable-width comparisons in the linked serial library. Both the serial and parallel implementations carried the same 288-byte refill. These comparisons establish provenance. They do not attribute the time difference to a particular change.

The [kernel replay](diagnosis/kernel-identities.json) reproduced the exact 2,880-byte producer and 60-byte rebase routine from archived Cranelift inputs, and the 288-byte refill from the original assembly. The producer generator also reproduced its recorded intermediate representation. All three regions matched the measured executable at their corresponding symbols. These checks run separately. The release contains no linked benchmark routines.

The [historical build bundle](../../../../../level6-m1/quality-fixtures/silesia-throughput/search-diagnostics/token-packets/rebuild-inputs.tar.gz) contains the scheduler in `probe-host.rs`, dispatcher in `fixture-wrap.c` and packet consumer in `primary.S`. Its four patched branch locations belong to the original parser only. Carrying this schedule into checked code requires invocation-local storage for the input and page owners, bounded work and memory for the producers, validation of scan position, floor, history and capacity at consumption, and a join on every exit. This work affects large inputs. The frozen serial object is the reference for the fixture path.

The relocated static archive has SHA-256 `f0a4c2102744c23d1ecc4e31d13c9d49eaf1091d6da991556a7ee0c8a89ebc75`. Every file in the compressed package was compared with the verified build. The production C11 consumer passed. The [linker log](build/consumer-link.stderr.gz) records platform metadata warnings for the generated objects.

## One call per implementation and case

Mech elapsed time divided by libdeflate elapsed time gives the ratio. Lower is faster. Totals sum the individual calls. The first encoder alternated by case without warmups. Mech timing covers the public invocation on a prepared context. The reference interval includes compressor creation, output allocation, prefix copy, compression and compressor release. Input loading, validation and result release are outside the intervals. These observations are diagnostic. Neither level has qualified for the historical win counts in this archive.

| Level | Suite | Elapsed wins | Mech s | libdeflate s | Elapsed ratio | Thread CPU ratio | Prior elapsed ratio | Same bytes as C |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 6 | Fixtures | 63/81 | 0.030531 | 0.050129 | 0.6090× | 0.6092× | 0.5785× | 74/81 |
| 6 | Silesia | 0/12 | 3.113871 | 1.978164 | 1.5741× | 1.5742× | 1.2993× | 12/12 |
| 12 | Fixtures | 54/81 | 0.353491 | 0.488328 | 0.7239× | 0.7240× | 0.7385× | 81/81 |
| 12 | Silesia | 11/12 | 29.146172 | 37.348817 | 0.7804× | 0.8282× | 0.8507× | 12/12 |

Level 6 Silesia used 1.5742× the reference thread CPU time, against 1.5608× previously. The new arithmetic alone has not demonstrated a speed gain. The [previous pass](../checked-halfword-groups/README.md) used the same driver and a separate run. System load varied, particularly during the previous Level 6 pass. Level 12 produced exactly the same object in both runs. On this pass the reference used 37.349 s elapsed and 35.136 s of thread CPU, with most of that difference on webster, ooffice and samba. The 11 elapsed wins also held on thread CPU. The only loss was x-ray at 1.0496× elapsed. The mr win at 0.9922× was close. Independent single passes cannot isolate the change in speed. The thread CPU columns show the measured on-thread time, excluding time descheduled. Short invocations are sensitive to cold-start effects. All observations were kept. The first case was empty, which took 236.0 µs in Level 6 versus 16.9 µs for the reference. That first call is included in the totals.

All 186 Mech streams matched the frozen outputs and inflated independently. Every reference stream also inflated. Level 6 produced 2,555,263 fixture bytes against 2,555,922 for the reference, with seven smaller streams. The two Level 6 Silesia totals were both 67,509,984 bytes. At Level 12 every stream matched the reference, with 2,505,599 fixture bytes and 64,681,628 Silesia bytes. Totals omit caller prefixes.

[All Level 6 rows](quick6.json) · [All Level 12 rows](quick12.json) · [Totals and losses](totals.json)

## Silesia by file

| File | L6 Mech ms | L6 C ms | L6 elapsed | L6 CPU | L12 Mech ms | L12 C ms | L12 elapsed | L12 CPU |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dickens | 219.20 | 152.06 | 1.442× | 1.442× | 1051.47 | 1346.13 | 0.781× | 0.782× |
| mozilla | 800.99 | 499.88 | 1.602× | 1.602× | 5305.32 | 6086.83 | 0.872× | 0.872× |
| mr | 207.09 | 108.43 | 1.910× | 1.910× | 2250.78 | 2268.37 | 0.992× | 0.992× |
| nci | 277.93 | 160.14 | 1.736× | 1.736× | 7731.24 | 9099.61 | 0.850× | 0.850× |
| ooffice | 114.67 | 75.28 | 1.523× | 1.523× | 461.23 | 1340.62 | 0.344× | 0.645× |
| osdb | 119.07 | 81.08 | 1.468× | 1.468× | 792.00 | 897.18 | 0.883× | 0.889× |
| reymont | 139.72 | 84.49 | 1.654× | 1.654× | 897.91 | 1227.77 | 0.731× | 0.731× |
| samba | 264.50 | 169.05 | 1.565× | 1.565× | 3070.97 | 4138.81 | 0.742× | 0.806× |
| sao | 153.63 | 106.86 | 1.438× | 1.438× | 394.86 | 410.57 | 0.962× | 0.964× |
| webster | 615.66 | 431.66 | 1.426× | 1.426× | 5788.65 | 8933.56 | 0.648× | 0.747× |
| x-ray | 155.17 | 79.68 | 1.947× | 1.948× | 395.61 | 376.93 | 1.050× | 1.056× |
| xml | 46.25 | 29.55 | 1.565× | 1.565× | 1006.13 | 1222.44 | 0.823× | 0.823× |

## Build checks

Source and independently decoded bytecode emitted identical object bytes, revisions, inventories and checked resources for [Level 6](forms/level6/results.json) and [Level 12](forms/level12/results.json). Both bytecode hashes match the preceding build. The verifier compared the sections, alignments and relocations of the diagnostic and packaged objects. The Level 6 link symbol rename changes the object digest.

| Level | Code bytes | Stack bytes | Work policy | Work nodes |
| --- | ---: | ---: | ---: | ---: |
| 6 | 668,748 | 16,992 | 9 | 1,102 |
| 12 | 67,120 | 11,536 | 9 | 1,219 |

The 193 distinct focused checks cover [two new native tests](tests/sliding_products.log), [127 checked-entry tests](tests/compact-checked_entry.log), [30 invocation tests](tests/compact_invocation.log), [three admitted-length tests](tests/cfg_cleanup-admitted_lengths.log), [three collection-vector tests](tests/word_collection_vectors.log) and [28 traversal, owner and private-chain tests](tests/other.log). The [before](diagnosis/before.clif.gz) and [after](diagnosis/after.clif.gz) extracts show one checked phase during standalone inspection. The independent [archive comparison](diagnosis/compare-products.py) checks the packaged instructions.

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

The commands below reproduce the historical checks without running a timing campaign. Use the benchmark checkout, compiler checkout and recovered reference directory above on arm64 macOS. The kernel replay reads files from the pinned benchmark commit, uses a fresh directory and requires the pinned Rust dependencies in the local cache.

```sh
python3 -B diagnosis/replay-kernels.py "$BENCH_CHECKOUT" "$COMPILER_CHECKOUT" "$REFERENCE/level6/inputs/actors/mech/worker" "$FRESH_REPLAY"
python3 -B diagnosis/dispatch.py "$BENCH_CHECKOUT/experiments/mech/mechdeflate-cranelift-v1/level6-m1" "$REFERENCE" "$FRESH_REPLAY/dispatch.json"
cmp diagnosis/dispatch.json "$FRESH_REPLAY/dispatch.json"
```
