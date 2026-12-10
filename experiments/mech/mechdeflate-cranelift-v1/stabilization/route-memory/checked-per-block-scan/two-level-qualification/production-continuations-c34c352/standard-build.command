CARGO_BUILD_JOBS=1 cargo +nightly-2026-03-03 build --release --locked --offline -p mech --no-default-features --features full_compiler,cranelift_build --bin mech --message-format=json
