# M1 packed header and scan resource replay

The compiler revision, source tree, executable, and checked inventories are
bound in `expected-inventories.json`. Both encoders use the frozen source,
configurations and compile limits. The combined consumer stays on hold until
both public entries emit through the checked backend.

## Reproduce the frozen and reduced builds

Use a clean compiler checkout at the recorded revision on an Apple M1 with
`nightly-2026-03-03` and the offline dependency cache. Run the standard CLI build
and save its Cargo artifact catalog for the regression harness.

```sh
CARGO_BUILD_JOBS=1 cargo +nightly-2026-03-03 build --release --locked --offline \
  -p mech --no-default-features --features full_compiler,cranelift_build \
  --bin mech --message-format=json > /path/to/standard-artifacts.jsonl

bash capture-successor.sh /path/to/mech /path/to/release/mech \
  /path/to/fresh-results /path/to/two-level-qualification
python3 -B verify-successor.py /path/to/fresh-results \
  /path/to/two-level-qualification expected-inventories.json
```

The replay captures both frozen builds, the combined command, the reduced
tree, scan and writer witnesses, and the relocated alphabet consumer. The
verifier checks the executable and archive bytes when present and binds the
alphabet report to its package manifest. Relocation changes the lexical
document revision of the reduced source. The verifier checks that each such
revision agrees with the lexical factory revision before comparing the rest
of the inventory.

## Reproduce the regressions

```sh
python3 -B regression-harness/run-regressions.py /path/to/mech \
  /path/to/fresh-regressions --artifacts /path/to/standard-artifacts.jsonl
python3 -B selected-work/replay.py /path/to/mech \
  /path/to/standard-artifacts.jsonl /path/to/fresh-selected-checks
```

The selected tests include a hand-counted nested traversal, alternative
branch costs, a whole-call scan budget and actual Cranelift read and write
shapes. The invocation tests cover typed lengths, cache and slide boundaries,
invalid records, work and memory denial, and same-context retry. The linked
regression harness exports the 12 artifacts for the separate v8 identity
check. The source and decoded writer probes are in `stored-writer/`.

The reduced scan uses a diagnostic byte as output. Its source proof checks
work and ownership and carries no compression measurement. Both timing
campaigns remain pending until the frozen two-level archive passes the
production C11 consumer and public binding smoke test.


## Recorded result

Compiler `a9e83d2fe56ff2f5598272bf1651672a06bd9eec` and tree `c633a67f79ed420a369cdb70a0b9e777e3a26ade` produced the standard
M1 executable with SHA-256 `d2e88f37907df0d288762b7332af9c8bdf8d01edce99f1c4153b3726e2602f02`.

The frozen Level 6 packed-run producer is consumed at 2946 → 2945,
14826 → 14825, and 19008 → 19007. The literal block traversal now
carries a common initialized-prefix bound across its stored, fixed,
and dynamic writer arms. With input length N and prefix length P, the
bound is P + 2N + 597B for B = 1 + floor(max(N − 1, 0) / 4096). The
first remaining Level 6 gate is selected copying and publication at
stored append 3759 in edge 3723 → 3722. The reduced literal caller
reaches the same gate at append 327.

The frozen Level 12, combined, and reduced scan commands reach the
whole-entry gate at 476 → 475. The reduced scan has bounds for all
35 loop scopes and 207 of 287 local effects.
The frozen scan has bounds for 37 of 81
loop scopes and 316 of 594 local effects.
The first remaining effect in both is the U16 table read at site 656.
Its one-based selector is 131072 + 2 × (hash3 & 65535) + 1. The current
row has 262144 initialized elements. The compiler still needs the
selector proof and its connection to the current table owner. The
paired read at 658 and replacement at 660 use the same two-word slot.

The reduced scan now bounds its diagnostic output by the caller prefix
plus at most one byte per visited block and one terminal flush byte.
The compiler still needs the output publication and selected effect
ledger. The production work policy v9 passes the runtime and selected
accounting tests.

The relocated alphabet archive has SHA-256 `500ccb6a949566c3aaf97591e5a457e072c16cd87c8565aaab3375d05b22979d`.
The outside C11 consumer returned 0 and 3. The focused, selected-code,
invocation, linked and packaging checks passed. All 12 v8 artifacts
match the seals. The production archives and timing campaigns require
the remaining ownership and selected publication proofs.
