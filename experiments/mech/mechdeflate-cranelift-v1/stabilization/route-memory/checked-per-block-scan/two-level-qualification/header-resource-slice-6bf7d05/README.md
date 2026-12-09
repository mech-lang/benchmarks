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

Compiler `6bf7d0531dd3b6d35fea403435f237c458ed26a0` and tree `4cd5f2df0b66eb589a640a4bed35e20b4c89759a` produced the standard
M1 executable with SHA-256 `9fb211bb05fe5bc34385bf7f6cb02288176c5b65805a379b912105642012e347`.

The frozen Level 6 literal-quad loop at edge 4643 → 4642 retains its current
row through both append outcomes and the loop return. The reduced witness
exercises the same proof at edge 427 → 426. The stored writer still needs
the initialized prefix that spans the caller's writer arms.

The Level 12 sampler's 256-byte row now carries its exact initialized extent
into the consuming search. The reduced scan retains bounds for all 35 loop
scopes and 154 of 287 local effects. The first remaining effect is the
match-table length at site 580.

The 26 focused checks passed against the same compiler tree. The standard CLI
replayed both frozen refusals, the combined refusal and the reduced witnesses.
The relocated alphabet archive has SHA-256 `08d34e98c6fb6b65994121d3f6cac6d7cc9335d1ed6b0a15b358e3ae5edc403b`.
Its outside C11 consumer returned 0 and 3. All 12 sealed v8 digests match in
the preceding compiler's completed linked run, preserved in
`retained-v8-f8b6a95`.
