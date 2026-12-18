set -eu
umask 077
cd "$JOB"
export CARGO_BUILD_JOBS=1 CARGO_NET_OFFLINE=true CARGO_TARGET_DIR="$JOB/worker-target" RUSTUP_TOOLCHAIN=nightly-2026-03-03 MECH_INLINE_OWNER_RECORDS=12
for mode in demand startup;do
 h=worker-$mode
 cmp "$h/src/lib.rs" startup-lib/build/src/lib.rs
 (cd "$h"; cargo +nightly-2026-03-03 build --offline --release --locked --message-format=json >build.jsonl 2>build.log) || { tail -18 "$h/build.log"|cut -c1-133;exit 1; }
 grep -F "Compiling mech-gpu" "$h/build.log" || exit 2
 cp -c "$CARGO_TARGET_DIR/release/libmech_compact_library_host.a" "$h/lib.a"
 cc -O2 -std=c11 -Werror -Wall -Wextra -Istartup-lib/include -Ipilot panel/matched.c pilot/encoder.o pilot/libdeflate-alloc.o pilot/libdeflate-arm.o startup-lib/build/program.o startup-lib/levels/6/program.o host-ab1/allocator.o "$h/lib.a" -liconv -lresolv -lz -pthread -Wl,-map,"$h/link.map" -o "$h/probe"
 test "$(grep -c 'program.o$' "$h/link.map")" = 2
 shasum -a 256 "$h/lib.a" "$h/src/lib.rs" "$h/probe" "$h/Cargo.toml" "$h/Cargo.lock" "$h/link.map" "$h/build.jsonl" startup-lib/build/program.o startup-lib/levels/6/program.o trial-"$mode"/hosts/gpu/src/native_artifact/compact_runtime/sliding_history.rs > "$h/receipt.sha256"
 shasum -a 256 -c "$h/receipt.sha256" >/dev/null
done
