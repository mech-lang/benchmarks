# Arbitrary-precision integers for Roc

The pi-digits program keeps the spigot state, both digit extractions, digit
selection and output in Roc. The platform exposes immutable integers with
addition, subtraction, multiplication, floor division, equality and decimal
conversion. The same bindings work for signed operands of arbitrary size.
The native arithmetic uses [Rug 1.28.1](https://gitlab.com/tspiteri/rug)
and [GMP 6.3.0](https://gmplib.org/). The workload permits third-party
arithmetic libraries. [Benchmarks Game pi-digits specification](https://benchmarksgame-team.pages.debian.net/benchmarksgame/description/pidigits.html)

The basic-cli resource system owns each integer until Roc releases its last
reference. The arithmetic check exercises signed operations, aliased inputs,
division by zero and decimal conversion against Python integers. The diagnostic
enables the platform's live-handle report. [Arithmetic check](check.roc)

To reproduce the Apple Silicon host, start in the benchmark repository with
Roc 0.1.0 on the path and Rust toolchain nightly-2026-07-31 installed.
Use a separate checkout for the numeric host.

~~~sh
base="$PWD/experiments/roc/v0.1.0"
host_src="$base/.build/gmp-basic-cli"
roc_src="$base/.build/roc-src"
bindings="$base/native-integer-platform"
mkdir -p "$base/.build"
git clone --depth 1 --branch 0.28.1 https://github.com/roc-lang/basic-cli.git "$host_src"
git clone --depth 1 --filter=blob:none --sparse --branch 0.1.0 https://github.com/roc-lang/roc.git "$roc_src"
git -C "$roc_src" sparse-checkout set src/glue
git -C "$host_src" apply "$bindings/basic-cli.patch"
cp "$bindings/BigInteger.roc" "$host_src/platform/"
cp "$bindings/native_integer.rs" "$host_src/src/"
export ROC_CACHE_DIR="$base/.build/cache"
roc glue --no-cache "$roc_src/src/glue/src/RustGlue.roc" "$host_src/src" "$host_src/platform/main.roc"
(
  cd "$host_src" || exit 1
  RUSTFLAGS=-Crelocation-model=pic CFLAGS_aarch64_apple_darwin=-fPIC \
    cargo +nightly-2026-07-31 build --locked --release --lib --jobs=2
)
mkdir -p "$host_src/platform/targets/arm64mac"
cp "$host_src/target/release/libhost.a" "$host_src/platform/targets/arm64mac/"
~~~

The measurement manifest records the application, bindings, generated ABI,
host archive and dependency pins. [Measurement manifest](../candidates/pidigits-gmp/toolchain.json)

To check the bindings independently in both modes, keep the host and cache
from the build above. Byte-for-byte comparisons cover 484 signed arithmetic
cases. Each diagnostic also reports the number of live integer handles.

~~~sh
probe="$base/.build/gmp-check"
mkdir -p "$probe"
python3 "$bindings/fixtures.py" "$probe/input.txt" "$probe/expected.txt"
roc build --opt=speed --jobs=1 --output="$probe/check" "$bindings/check.roc"
BASIC_CLI_LIVE_HANDLES=1 "$probe/check" < "$probe/input.txt" > "$probe/aot.txt"
BASIC_CLI_LIVE_HANDLES=1 roc run --opt=interpreter --no-cache --no-color --jobs=1 "$bindings/check.roc" < "$probe/input.txt" > "$probe/interpreter.txt"
cmp "$probe/expected.txt" "$probe/aot.txt"
cmp "$probe/expected.txt" "$probe/interpreter.txt"
~~~
