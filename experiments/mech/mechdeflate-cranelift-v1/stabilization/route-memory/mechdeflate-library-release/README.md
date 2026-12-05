# MechDeflate library admission checkpoint on M1

The checked encoder hit a numeric limit of 4,096 iteration blocks and required 8,223. Raising only that allowance to 16,384 exposed the first semantic refusal, “checked countdown composition admits only one outermost Tail.” The pinned level-12 input has 56 reachable Tails and 25 reachable collection loops. Sixteen collections have a Tail ancestor. The v7 work contract represents one certified Tail and a collection forest. Checking the real encoder requires a way to compose bounded Tail activations, including nested activations, and preserve native failure sites, prepayment and ownership through them.

The first run used the corrected compiler's checked emitter directly with the retained source catalog and saved policy. The encoder hash begins `653597f0`. The different `55cb2e69` source in the #1019 campaign has its own inventory. `multiple-tails.mec` reproduces the semantic refusal in a small program with two byte inputs and a byte-row result.

The three new regression programs ran through the existing linked public runtime from source and independently decoded bytecode. The compiler correction is `8fd7ad10821c53fbeeff4a95fa2f641edbd94b5f`. [Correction review](https://github.com/mech-lang/mech/pull/1019#issuecomment-7432948832)

The published historical CLI rebuilt the promoted source with all five profiles selected. The diagnostic object and metadata matched the frozen SHA-256 pins. Source bytecode differed at serialization. The canonical source root changed the four nominal-enum identities, the numbering of two enum schemas and the qualified root output name. The object and native metadata were byte-identical despite these changes. The historical comparison and field-level differences are under `diagnostic-historical-cli/`. [Historical compiler receipt](https://github.com/mech-lang/benchmarks/tree/73e8e4ebfa841cd0c2ad288c06c3cf1e8e339a77/experiments/mech/mechdeflate-cranelift-v1/stabilization/route-memory/7efb71ff5fcc528c9711df525d422b69bf7dbf6d/compiler-profile-package-m1)

The candidate is available at `978043b621d45523ae5434a80e73373b987bae32`, tree `d34fd09fcd70fab6a722aafa6884abb471ebce54`. The full-catalog release CLI type check and the checked compiler type check passed. The candidate runtime relinked and executed the four original v7 modules in both forms, as well as the retained v1 and v2 suites. Both v7 forms linked a runtime-only crate with SHA-256 `fd60516cf1aa2bc7f9709dca2da30cd996983b89e65ae5c0d29831cd5247480a`.
[Corrected parent to product](https://github.com/mech-lang/mech/compare/8fd7ad10821c53fbeeff4a95fa2f641edbd94b5f...978043b621d45523ae5434a80e73373b987bae32)

The optimized CLI built on Apple M1 in 66m 29s using the locked full-catalog release command. Its SHA-256 is `c4170d5bdda30c9fc9a812eb71172d5d46903142a6c256be9af5c3ce58ecaaeb`. The source route passed its retained canonical source catalog from `mech_stdlib::source_catalog` to the compiler. Both diagnostic modes selected all five saved profiles. The source route matched the native object and metadata pins and reproduced the same source bytecode as the historical CLI. The separate frozen-bytecode replay matched all three historical pins. The detailed comparison and provenance are under `diagnostic-candidate/`.

The candidate's checked library command reproduced the exact refusal for the 56-Tail encoder and for the 325-byte two-Tail reproducer. Both refused before profile selection and published no package. At the default limits the candidate CLI reported 8,223 iteration blocks required and 4,096 allowed. Raising only that dimension to 16,384 exposed the same semantic refusal. The exact encoder has two outermost Tails, 54 nested Tails and 25 collection loops. The next design increment is a compositional progress and ownership proof for two bounded Tail activations feeding a byte-row result. The nested activations in the full encoder still need their own resource proof.

## Stored-block package witness

The normal candidate CLI compiled the supported two-row stored-block witness and published the verified header, archive and manifest for Apple arm64. The package uses 12 inline owner records and mimalloc 2.1.7. Its compiled module uses transport version 2 and work contract version 3. The package compiler used the witness's two existing stored-block settings. The exact level-12 encoder's five profiles were verified in the diagnostic and never reached selection in the refused checked build.

From this evidence directory, extract the moved package and build the independent C11 consumer. The consumer uses system zlib to check raw DEFLATE inflation.

```sh
tar -xzf stored-witness/stored-witness.tar.gz
cc -std=c11 -Wall -Wextra -Werror -Istored-witness/include consumer.c \
  stored-witness/lib/libmechdeflate.a -liconv -lresolv -lz \
  -Wl,-map,consumer.map -o consumer
./consumer
python3 -B verify-checkpoint.py stored-witness
```

The consumer verified empty, short and compressible input, initialized prefix bytes with spare capacity, separate live backing and prior-result prefix reuse, output preservation and same-context recovery, and result release after context destruction. It measured a 67,426-unit work requirement for the dense test and verified denial at 67,425 units. The native backing denial was status 103,426 at site 59 with the prior 64-byte capacity still retained. A one-byte change to a copy of the genuine module's runtime fingerprint was rejected at context creation. The unmodified linked archive and public entry points are identified in the receipts and link map. Apple ld warned that the Cranelift object has no platform load command and inferred macOS.

## Rebuild on Apple arm64

Build the CLI at the product commit with the locked toolchain:

```sh
cargo +nightly-2026-03-03 build --release --locked --offline -p mech \
  --no-default-features --features full_compiler,cranelift_build --bin mech
mkdir -p dist
target/release/mech --no-config build libraries/mechdeflate/mechdeflate.mec \
  --backend cranelift --emit compact-library \
  --compiler-config libraries/mechdeflate/compiler.mcfg \
  --native-compile-limits libraries/mechdeflate/native-compile-limits.json \
  --out dist/mechdeflate
```

Use the same command with the extracted witness's `source/mechdeflate.mec`, `compiler.mcfg`, and `native-compile-limits.json` for the supported package. Choose a fresh output directory. The standard encoder command above reproduces the admission refusal.

All 106 retained v1–v6 objects and the original four v7 programs executed in both forms against the candidate runtime. Both countdown admission selections, 22 checked-entry tests, and 22 invocation tests passed. The scripts and logs record the actual optimized dependency fingerprints used for the focused Rust selections. The encoder has no qualified static archive and the 81 fixtures and 12 Silesia files have no new timing results.
