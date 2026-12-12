# Standard MechDeflate archive with AArch64 field reuse

The standard CLI built one Apple arm64 static library with Levels 6 and 12. The Level 12 object matches the faster literal tally trial byte for byte. The Level 6 object matches the preceding archive. The C11 consumer passed the exact work, backing and stack boundaries. Concurrent Level 6 calls and the 8 MiB fallback passed. All 186 streams matched the frozen bytes and independently inflated. All 222 Cranelift tests passed. [Mech source](https://github.com/mech-lang/mech/commit/e5af6d972bcc86617b9d7e051cc94ed09297abc7) · [Archive](mechdeflate.tar.gz) · [Checksum](archive.sha256) · [Object hashes](program-objects.sha256) · [Checks](checks)

Each direct pass made one timed invocation per implementation and case, with alternating implementation order. [Level 6 observations](level6.json.gz) · [Level 12 observations](level12.json.gz)

| Level | Suite | Previous wins | New wins | Mech s | libdeflate s | Mech / libdeflate |
|---|---|---:|---:|---:|---:|---:|
| 6 | Fixtures | 65/81 | 64/81 | 0.039730 | 0.057977 | 0.6853× |
| 6 | Silesia | 12/12 | 12/12 | 1.447442 | 1.887896 | 0.7667× |
| 12 | Fixtures | 68/81 | 67/81 | 0.349833 | 0.487436 | 0.7177× |
| 12 | Silesia | 11/12 | 12/12 | 27.928215 | 33.491413 | 0.8339× |

Level 12 x-ray took 344.269 ms against 344.931 ms on that pass. In the additional matched archive check it won 4/4 timed calls with medians of 343.816 ms for Mech and 345.052 ms for libdeflate. The matched fixture counts went from 75/81 to 78/81 at Level 6 and from 74/81 to 77/81 at Level 12. [Level 6 matched results](level6-matched.json.gz) · [Level 12 matched results](level12-matched.json.gz)

## Rebuild

Use the source revision above and the pinned macOS arm64 toolchain. The package contains the exact source, configuration, profile pins, compile limits and build receipts.

~~~sh
cargo +nightly-2026-03-03 build --release --locked --offline -p mech   --no-default-features --features full_compiler,cranelift_build --bin mech
bash libraries/mechdeflate/build-two-level.sh target/release/mech dist/mechdeflate
~~~

[Package manifest](manifest.json) · [Timing replay](../../../replay)
