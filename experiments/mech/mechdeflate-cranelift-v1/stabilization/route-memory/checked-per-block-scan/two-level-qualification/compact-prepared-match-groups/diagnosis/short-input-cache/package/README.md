# Apple M1 two-level MechDeflate archive

The standard CLI emitted and relocated this archive. The Level 12 object matches the measured smaller-cache object. The Level 6 object is byte-identical to the preceding package. The C11 backing, work, stack, concurrency and retry checks passed. All 186 streams matched the frozen hashes and independently inflated. [Compiler change](https://github.com/mech-lang/mech/commit/1a93564ebb02773156997644e9961456cd512cd7) · [Archive](mechdeflate.tar.gz) · [Manifest](manifest.json) · [Checks](checks)

The direct run used one timed call per implementation and case, alternating implementation order. The times below sum elapsed times over the suite. [Level 6 rows](level6-direct.json.gz) · [Level 12 rows](level12-direct.json.gz)

| Level | Suite | Wins | Mech s | libdeflate s | Mech / libdeflate |
|---|---|---:|---:|---:|---:|
| 6 | Fixtures | 63/81 | 0.033468 | 0.052421 | 0.6385× |
| 6 | Silesia | 12/12 | 1.434605 | 1.873431 | 0.7658× |
| 12 | Fixtures | 66/81 | 0.350855 | 0.488645 | 0.7180× |
| 12 | Silesia | 12/12 | 27.923273 | 33.511498 | 0.8332× |

The matched run alternated archive and implementation order after one recorded warmup. Per-fixture medians used two timed calls. X-ray used four. The Level 12 x-ray direct result was 344.292 ms versus 344.713 ms. The matched medians were 343.693 ms versus 344.663 ms. [Level 6 observations](level6-matched.json.gz) · [Level 12 observations](level12-matched.json.gz)

| Level | Previous archive | This archive |
|---|---:|---:|
| 6 | 75/81 | 77/81 |
| 12 | 75/81 | 78/81 |

## Rebuild

Use the pinned compiler revision and an Apple arm64 host. The package includes both encoder sources, settings and the selected profile files.

~~~sh
cargo +nightly-2026-03-03 build --release --locked --offline -p mech \
  --no-default-features --features full_compiler,cranelift_build --bin mech
bash libraries/mechdeflate/build-two-level.sh target/release/mech dist/mechdeflate
~~~

[Timing replay and comparator](../../../replay)
