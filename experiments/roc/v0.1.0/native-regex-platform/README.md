# Native byte regex for Roc 0.1.0

The [Roc application](../candidates/regexredux-native-library/source.roc) reads
stdin, supplies each pattern, controls the order of the operations, and writes
stdout. The [Roc declarations](NativeRegex.roc) expose a match count and a
literal byte replacement. Both call [Rust regex](https://github.com/rust-lang/regex)
1.13.1 in the same process. Each call compiles the pattern it receives. Errors
return to Roc. The [bindings](native_regex.rs) apply to arbitrary byte strings
and contain no benchmark patterns.

The base platform is [basic-cli 0.28.1](https://github.com/roc-lang/basic-cli/tree/4bc39663b90e5117e3fd5e4fbb740e7138df5965).
The [patch](basic-cli.patch) registers the two functions, uses the compiler’s
generated command-error aliases, and pins the Rust dependencies. The [measurement
plan](../candidates/regexredux-native-library/toolchain.json) records the
compiler, generated bindings, actual host archive and source hashes. The Roc
application and the authored platform bindings have separate line counts.

To rebuild the measured host on Apple Silicon macOS, start in the benchmark
repository root with Roc 0.1.0 available as `roc`, Rust toolchain
`nightly-2026-07-31` installed, and fresh directories for the two checkouts.

```sh
base="$PWD/experiments/roc/v0.1.0"
host_src="$base/.build/basic-cli-src"
roc_src="$base/.build/roc-src"
bindings="$base/native-regex-platform"
mkdir -p "$base/.build"
git clone --depth 1 --branch 0.28.1 https://github.com/roc-lang/basic-cli.git "$host_src"
git clone --depth 1 --filter=blob:none --sparse --branch 0.1.0 https://github.com/roc-lang/roc.git "$roc_src"
git -C "$roc_src" sparse-checkout set src/glue
git -C "$host_src" apply "$bindings/basic-cli.patch"
cp "$bindings/NativeRegex.roc" "$host_src/platform/"
cp "$bindings/native_regex.rs" "$host_src/src/"
export ROC_CACHE_DIR="$base/.build/cache"
roc glue --no-cache "$roc_src/src/glue/src/RustGlue.roc" "$host_src/src" "$host_src/platform/main.roc"
(
  cd "$host_src" || exit 1
  RUSTFLAGS=-Crelocation-model=pic CFLAGS_aarch64_apple_darwin=-fPIC \
    cargo +nightly-2026-07-31 build --locked --release --lib --jobs=2
)
mkdir -p "$host_src/platform/targets/arm64mac"
cp "$host_src/target/release/libhost.a" "$host_src/platform/targets/arm64mac/"
```

The interpreter command is `roc run --opt=interpreter --no-cache --no-color
--jobs=1 experiments/roc/v0.1.0/candidates/regexredux-native-library/source.roc`
with the suite’s full regex FASTA file on stdin. Each observation includes
loading the Roc source, preparing the interpreter, all regex operations, output
and process exit.
