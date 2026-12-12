# Level 6 shifted-mask archive on Apple M1

The standard CLI built one static library with Levels 6 and 12. Its Level 6 object matches the checked shifted-mask trial, which gained two fixture wins in the paired screen. Its Level 12 object matches the previous archive byte for byte. The relocated C11 consumer, exact resource boundaries, concurrent Level 6 calls and 8 MiB fallback passed. All 211 Cranelift tests passed. All 186 Mech streams matched the frozen bytes and inflated independently. [Compiler commit](https://github.com/mech-lang/mech/commit/34f7e927d28f1a5b42661a4bf7d122ca533ebe6e) · [Archive](mechdeflate.tar.gz) · [Checksum](archive.sha256) · [Object hashes](program-objects.sha256) · [Checks](checks)

## Direct comparison against libdeflate

The existing C11 driver made one timed invocation per implementation and case, alternating implementation order. Each level covers 81 fixtures and 12 Silesia files. The files retain every measurement, stream size, byte identity and thread CPU time. [Level 6 observations](level6.json.gz) · [Level 12 observations](level12.json.gz) · [Previous comparison](../../aarch64-bitfield-extract/package)

| Level | Suite | Previous wins | New wins | Mech s | libdeflate s | Mech / libdeflate |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 6 | Fixtures | 65/81 | 66/81 | 0.040109 | 0.057821 | 0.6937× |
| 6 | Silesia | 12/12 | 12/12 | 1.442132 | 1.873514 | 0.7697× |
| 12 | Fixtures | 68/81 | 68/81 | 0.349781 | 0.489008 | 0.7153× |
| 12 | Silesia | 11/12 | 12/12 | 27.920557 | 33.500889 | 0.8334× |

Level 12 x-ray took 344.788 ms against 348.195 ms, an observed lead of 3.407 ms (0.979%). The previous archive ran the same Level 12 object in 344.711 ms against 344.610 ms. The libdeflate measurement rose by 3.585 ms between the two passes. The 12/12 Silesia counts describe this direct pass. [Paired shifted-mask trial](../README.md)

## Rebuild

Check out the recorded source revision and run the ordinary two-level build from the repository root. Use a fresh output directory.

```sh
cargo +nightly-2026-03-03 build --release --locked --offline -p mech \
  --no-default-features --features full_compiler,cranelift_build --bin mech
bash libraries/mechdeflate/build-two-level.sh target/release/mech dist/mechdeflate
```

The archive includes the saved configurations, profile pins, inputs used by the compilers, compile limits, runtime recipe and checked reports. [Compiler identity](compiler.revision) · [Package manifest](manifest.json) · [Build receipts](build) · [Timing replay](../../../replay)
