# Canonical Huffman codes and production scan accounting

Keep integration through #1002 on hold. The standard M1 compiler consumes
all three Huffman tree, length-count, width-assignment and canonical-code
proofs in the frozen Level 6 module, plus both packed suffix trims in each
call site. The next refusal is `block-packed-header-runs` at
`2946 → 2945`. The reduced tree driver reaches the same obligation at
`1434 → 1433`. Checked admission still needs to connect the advancing
run cursor and encoded token to the initialized frequency and item rows.

The frozen Level 12 module discharges the packed-skip entry premises. The
compiler verifies the actual public allocation, fresh record and skipped
header budgets, checkpoint and rewind suffix, and zero or rewound pointer
with the correct carried row. It also bounds the preserved-shape rebase
at `516 → 514` to 262,144 U16 entries and verifies the 32,768-byte slide
schedule. The gate at `optimal-block-loop`, `476 → 475`, still requires
full-entry work and heap ownership. The combined command surfaces that
same refusal. The independent and combined builds all retain their stderr,
proof inventories, input hashes and exit codes.

The reduced Level 12 driver keeps the production dispatch, allocation,
scan and carry. It replaces block planning and writing with a diagnostic
byte append. Its 3,006 lowered blocks reproduce the same scan refusal and
entry proof, compared with 8,223 blocks for the frozen encoder.

    CARGO_BUILD_JOBS=1 cargo +nightly-2026-03-03 build --release --locked --offline -p mech --no-default-features --features full_compiler,cranelift_build --bin mech
    bash replay-frontiers.sh /path/to/mech /path/to/release/mech /path/to/new-results alphabet-witness
    python3 -B verify-tree-scan-slice.py /path/to/new-results tree-scan-slice-110d084

From the qualification directory, create the reduced source and capture
the same checked build in a fresh directory. It is a diagnostic encoder
driver and its bytes have no production benchmark meaning.

    mkdir /path/to/scan-work
    python3 -B reduce-level12-scan-work.py /path/to/mech/libraries/mechdeflate/mechdeflate.mec /path/to/scan-work/scan_work.mec
    cd /path/to/mech
    shasum -a 256 /path/to/release/mech > /path/to/scan-work/compiler.sha256
    shasum -a 256 /path/to/scan-work/scan_work.mec libraries/mechdeflate/compiler.mcfg libraries/mechdeflate/native-compile-limits.json > /path/to/scan-work/inputs.sha256
    code=0
    /path/to/release/mech --no-config build /path/to/scan-work/scan_work.mec --backend cranelift --emit compact-library --compiler-config libraries/mechdeflate/compiler.mcfg --native-compile-limits libraries/mechdeflate/native-compile-limits.json --out /path/to/scan-work/package > /path/to/scan-work/scan.stdout 2> /path/to/scan-work/scan.stderr || code=$?
    printf '%s\n' "$code" > /path/to/scan-work/scan.exit

When verifying the replay, pass `--scan-work /path/to/scan-work` to
compare the reduced driver's executable, input hashes and refusal.

The separately relocated alphabet witness returned 0 and 3 from its public
C11 consumer. The combined production archive did not emit, so the
production C11 gate, public binding smoke and both timing campaigns remain
pending. The focused and retained test receipts identify their exact
executables and commands.
