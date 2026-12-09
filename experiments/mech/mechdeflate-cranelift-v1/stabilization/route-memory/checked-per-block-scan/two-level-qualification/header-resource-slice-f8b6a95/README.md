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

The standard M1 CLI is `f8b6a950677ffb31de33e2db22af117c097f803c`
with tree `fd336efe16da1d8a0714eab956377a8b22a454db`. The executable
SHA-256 is `2c64477ea2f6b28a09a4d359f890d80ae71bdf631b55295fdf1074a49ae26ec6`.

The frozen Level 6 build consumes the packed runs at edges 2946 → 2945,
14826 → 14825, and 19008 → 19007. Its first remaining obligation is the
initialized prefix at append 3759 in the stored-block writer, edge 3723 → 3722.
The reduced writer reproduces the same obligation at append 317 in edge
281 → 280. The reduced dynamic-header driver reaches the prefix-copy obligation
for the two flushes.

The frozen Level 12 build and the combined command reach scan edge 476 → 475.
The reduced scan accounts for all 35 reachable loop scopes. Its source
effect ledger covers 153 of 287 effects and first needs the initialized row
extent at metadata operation 428. The frozen scanner reaches that same
effect and its next unbounded loop begins at 2821.

The relocated alphabet witness passed its C11 consumer for empty and nonempty
inputs, returning 0 and 3. The archive SHA-256 is
`a1dfd08c909d5686cf63786b581b5b3345a59582b45393ac3376f33280784394`.
The 26 focused, 28 checked-entry, 29 invocation and seven packaging checks
passed. The linked C regressions and sealed v8 comparison are in progress.
