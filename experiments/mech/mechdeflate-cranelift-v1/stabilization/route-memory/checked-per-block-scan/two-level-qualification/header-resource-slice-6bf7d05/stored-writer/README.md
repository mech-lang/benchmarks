# Stored-block writer source certificate

Replay from a compiler checkout containing the stored-writer proof. Pass the `target/release/deps` directory from the standard M1 CLI build or its equivalent Cargo target directory.

```sh
python3 -B replay-stored-writer.py <compiler-checkout> <standard-build-release-deps> <fresh-results>
```

The wrapper compiles only the probe. It resolves the exact Core, Syntax and serialization crates from the selected Engine rlib's Rust metadata. Pass `--engine <rlib-basename>` when the release directory retains more than one Engine build. The receipt records their hashes, the checkout identity, imported proof source hashes, the generated source hashes and both certificate forms.

The frozen source is assembled from the checkout's Level 6 and shared sources. The reduced driver and all eleven refusal cases are generated from the same checkout. The probe calls the compiler's actual stored-writer and shape modules with the native scalar and buffer-plan catalog. It confirms local resource and carry facts before selection. Native emission still requires whole-entry prefix extents and selected-code accounting.
