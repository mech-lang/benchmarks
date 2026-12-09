# Huffman tree and production scan entry

The pinned standard CLI build used one Cargo job and the full compiler
catalog on M1. The recorded replay used the frozen encoders, configurations,
and limits from the release checkout.

    CARGO_BUILD_JOBS=1 cargo +nightly-2026-03-03 build --release --locked --offline -p mech --no-default-features --features full_compiler,cranelift_build --bin mech
    bash replay-frontiers.sh /path/to/mech /path/to/release/mech /path/to/new-results alphabet-witness
    python3 -B verify-tree-scan-slice.py /path/to/new-results tree-scan-slice-e226479

The Level 6 build consumes all three tree certificates, including
`1921 → 1920`. The next obligation is the descending length-count loop
`2220 → 2219`. The reduced driver advances to the same function at
`708 → 707`. The Level 12 and combined builds still surface
`476 → 475`. The production report identifies both ordinary continuation
limits, the public entry and returned scan cursor, and the input-dependent
cache allocation. It still requires the append budget, rewind and full-entry
work proof before admitting the packed-skip scan.

The separately relocated alphabet archive passed its C11 consumer. The
focused harness linked against the standard compiler build's GPU library
and passed all 21 tests in source and independently decoded forms. This slice
produced no combined production archive.
