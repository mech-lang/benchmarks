# Two-level MechDeflate static archive on Apple M1

The standard Cranelift CLI built one C11 static library using the exact checked Level 6 and Level 12 encoder objects measured in the paired comparison. The relocated consumer passed exact work, backing and native stack limits, denial and retry. Concurrent Level 6 calls and its 8 MiB fallback passed. All 221 vendored Cranelift tests passed. All 186 Mech streams matched the frozen bytes and independently inflated. [Mech source](https://github.com/mech-lang/mech/commit/aed822ef23b8609032c833900de65ac52e942752) · [Archive](mechdeflate.tar.gz) · [Checksum](archive.sha256) · [Object hashes](program-objects.sha256) · [Checks](checks)

Each level ran one timed invocation per implementation and case with alternating implementation order. The results cover all 81 fixtures and 12 Silesia files. [Level 6 observations](level6.json.gz) · [Level 12 observations](level12.json.gz) · [Level 6 matched archive observations](level6-matched.json.gz) · [Level 12 matched archive observations](level12-matched.json.gz) · [Candidate comparisons](../README.md)

| Level | Suite | Previous wins | New wins | Mech s | libdeflate s | Mech / libdeflate |
|---|---|---:|---:|---:|---:|---:|
| 6 | Fixtures | 66/81 | 65/81 | 0.039851 | 0.058683 | 0.6791× |
| 6 | Silesia | 12/12 | 12/12 | 1.438880 | 1.893794 | 0.7598× |
| 12 | Fixtures | 68/81 | 68/81 | 0.349954 | 0.487124 | 0.7184× |
| 12 | Silesia | 12/12 | 11/12 | 27.916437 | 33.503925 | 0.8332× |

The packaged Level 12 x-ray call took 344.837 ms against 344.761 ms.

The paired fixture counts for the exact archive differed from those of the diagnostic links. Level 6 went from 75/81 to 76/81 and Level 12 went from 77/81 to 76/81. The packaged Level 12 actor won all four matched x-ray calls, with leads of 0.418–0.924 ms. The direct pass lost x-ray by 0.076 ms and ended at 11/12 Silesia wins for Level 12.

## Rebuild

Check out the source revision above and use the normal Apple arm64 release build. The package contains the exact source, compiler settings, profiles, limits and build receipts.

~~~sh
cargo +nightly-2026-03-03 build --release --locked --offline -p mech   --no-default-features --features full_compiler,cranelift_build --bin mech
bash libraries/mechdeflate/build-two-level.sh target/release/mech dist/mechdeflate
~~~

[Package manifest](manifest.json) · [Timing replay](../../../replay)
