# Preparing checked sliding history on Apple M1

The checked Level 6 entry now lets three scoped workers prepare complete 16 KiB history pages for inputs above 1 MiB. Workers call a compiler-selected fill over their own bounded rows. The calling thread installs a ready page after the usual owner and geometry checks. It runs the original fill when a page is unavailable. Match searches continue on the calling thread. [Compiler change](https://github.com/mech-lang/mech/commit/4c4d31e82400d2e7f1fdad66eed6ec07c05d65af)

The runtime reserves 13,959,552 bytes for the page ring, private worker rows and requested thread stacks. Its reservation and worker scope end before the public call returns. A tight 8 MiB context took the serial path and returned the frozen xml output. Concurrent x-ray and xml calls in independent contexts also returned the frozen streams. [Concurrent public test](replay/verify-scoped-public.c) · [Stream hashes](concurrency)

## Standard archive

The archive checksum is `d92c297fbf9d9fc41f391529e6ee87c7fc19af1181501f2055ee5d25ef8b437a`. Both Mech encoders passed the relocated C11 consumer. All 186 outputs matched the frozen streams and inflated independently. Seven Level 6 fixture streams were smaller than libdeflate and 179 streams matched libdeflate byte for byte. [Archive](mechdeflate.tar.gz) · [Manifest](manifest.json) · [C11 consumer](consumer.stdout) · [Build identities](bindings.json)

Each row reports one call per case and actor. The first actor alternated by case. The ratio divides Mech time by libdeflate time. [All Level 6 observations](observations/archive-6.json) · [All Level 12 observations](observations/archive-12.json)

| Level | Suite | Wins | Mech s | libdeflate s | Time ratio |
| --- | --- | ---: | ---: | ---: | ---: |
| 6 | Fixtures | 62/81 | 0.040438 | 0.057379 | 0.7048× |
| 6 | Silesia | 0/12 | 2.774637 | 1.881300 | 1.4749× |
| 12 | Fixtures | 65/81 | 0.350987 | 0.487398 | 0.7201× |
| 12 | Silesia | 11/12 | 28.132062 | 33.491335 | 0.8400× |

## Matched diagnostic comparison

Linking the old Level 6 and the worker-enabled Level 6 objects to the same runtime isolated the generated change. Level 6 Silesia elapsed time fell from 2.951665 s to 2.774767 s, a 5.99% reduction. All twelve individual files improved and their compressed bytes matched. The prepared fixture comparison used one correctness call and one measured call per case and actor. [Diagnostic observations and link records](diagnostic) · [Totals](totals.json)

The reported thread CPU time covers the calling thread. It omits worker CPU time. The Level 6 source and decoded forms selected identical checked objects and resource records. The Level 12 object matched the previous archive byte for byte. The Level 6 selected stack bound is 49,472 bytes. [Source and decoded reports](forms) · [Focused test results](tests)

## Replaying original match queries

A separate diagnostic compiled the existing Mech match query with its typed history rows and a complete lookahead guard. Both the primary and lazy forms matched the recorded worker rules in checks across Silesia positions and match floors. This provides a source-derived function for the next stage of worker reuse. [Diagnostic source and observations](private-query)

The packed byte-store experiment remains separate. The selected Level 12 variant reduced x-ray time from 370.816 ms to 367.226 ms. The same peer ran in 344.015 ms. Level 6 refused its packed variant at the exact store check. [Packed store evidence](packed-stores)

## Rebuild

Use the pinned compiler checkout, the assembled winning Level 6 source from the existing release staging and a fresh package directory.

```sh
export RUSTUP_TOOLCHAIN=nightly-2026-03-03
cargo +nightly-2026-03-03 build --release --locked --offline -p mech --no-default-features --features full_compiler,cranelift_build --bin mech
bash libraries/mechdeflate/build-two-level.sh "${CARGO_TARGET_DIR:-$PWD/target}/release/mech" "$FRESH_PACKAGE" "$WINNING_LEVEL6"
```

Replay the checks against the archived artifact with the pinned compiler checkout and unpacked Silesia corpus. [Replay script](replay/check-archive.sh)
