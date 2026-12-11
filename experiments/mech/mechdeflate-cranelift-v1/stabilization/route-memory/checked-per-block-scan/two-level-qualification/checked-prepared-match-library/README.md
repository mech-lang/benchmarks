# Checked Level 6 match groups in the two-level MechDeflate library

The compiler emits both read-only Level 6 match queries from the certified scan. Scoped workers use the original refill over the immutable byte loan, then group complete matches with their literal and match counts. The caller checks the active page, floor, bounds, and exclusive rows before applying a group. The ordinary scan handles unavailable groups. The checked work and stack certificates include the worker and caller paths. [Compiler commit](https://github.com/mech-lang/mech/commit/43930c531f5da12cc37aebc5161188f27553dae8)

The standard build produced one Apple Silicon archive for Levels 6 and 12. The relocated C11 consumer passed, all 186 Mech streams matched the frozen output, and every stream inflated independently. Concurrent Level 6 calls and the 8 MiB fallback preserved their frozen streams. Source and decoded compilation produced identical Level 6 objects in the separate compiler-form check. The packaged Level 12 object has the previous archive's checksum. [Archive](mechdeflate.tar.gz) · [Manifest](manifest.json) · [Consumer](consumer.stdout) · [Concurrent and bounded calls](tests/checks.stdout) · [Object identities](forms/identities.json)

## M1 public C11 comparison

Each fixture used one timed invocation per actor with alternating actor order. The ratio gives total Mech elapsed time divided by total libdeflate elapsed time. All measured rows are retained. [Level 6](observations/level6.json) · [Level 12](observations/level12.json)

| Level | Suite | Wins | Mech s | libdeflate s | Ratio |
| --- | --- | ---: | ---: | ---: | ---: |
| 6 | fixtures | 64/81 | 0.038219 | 0.055493 | 0.6887× |
| 6 | silesia | 10/12 | 1.560770 | 1.875524 | 0.8322× |
| 12 | fixtures | 67/81 | 0.351467 | 0.486961 | 0.7218× |
| 12 | silesia | 11/12 | 27.974735 | 33.503021 | 0.8350× |

### Silesia cases at or above libdeflate time

| Level | File | Mech ms | libdeflate ms |
| --- | --- | ---: | ---: |
| 6 | nci | 175.222 | 148.455 |
| 6 | samba | 166.858 | 162.933 |
| 12 | x-ray | 350.849 | 344.814 |

## Matched Level 6 diagnostic

A separate C11 comparison linked the previous and grouped Level 6 objects with the same runtime. It alternated which driver ran first and kept each driver's peer times. The previous object won 0/12 at 2.802120 s. The grouped object won 10/12 at 1.555790 s against 1.870387 s. Each driver's outputs matched the same frozen streams. [Raw rows](diagnosis/silesia.json) · [Input checksums](diagnosis/inputs.sha256)

## Rebuild

Use the [recorded compiler revision](compiler.revision) and the standard build from the repository root.

```sh
cargo +nightly-2026-03-03 build --release --locked --offline -p mech \
  --no-default-features --features full_compiler,cranelift_build --bin mech
mkdir -p dist
bash libraries/mechdeflate/build-two-level.sh target/release/mech dist/mechdeflate
```

The package includes the source, configuration, profiles, checked reports, generated objects, and native runtime recipe. The archived benchmark commands expect the pinned fixtures, Silesia files, stream references, and libdeflate objects from the previous public qualification. [Build and benchmark replay](replay) · [Reference archive](../checked-append-span-admission) · [Package checksums](files.sha256)
