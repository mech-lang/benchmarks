# Five M1 trials leave the 14 reused fixture losses open

| M1 build | L6 reuse | L6 fresh | L12 reuse | L12 fresh | Gained / lost vs tuned 17 |
|---|---:|---:|---:|---:|---:|
| Default 17 | 49/81 | 58/81 | 3/81 | 7/81 | 0 / 193 |
| Tuned 17 | 72/81 | 81/81 | 76/81 | 81/81 | — |
| Reuse comparisons | 72/81 | 80/81 | 76/81 | 81/81 | 0 / 1 |
| Allow selects in all phases | 71/81 | 80/81 | 77/81 | 81/81 | 1 / 2 |
| Both changes | 71/81 | 80/81 | 76/81 | 81/81 | 0 / 2 |
| Retain branches | 70/81 | 81/81 | 76/81 | 81/81 | 0 / 2 |
| Select between available values | 68/81 | 79/81 | 76/81 | 81/81 | 0 / 6 |

The [matched M1 full results](../../../history-workers/comparison-17/findings.md) still stand. Fresh setup passed all 81 fixtures per tuned level and both policies passed all 12 Silesia files per level. With reuse, nine short calls, four 1 KiB comparisons and one 4 KiB comparison still lost. The five screens cover only fixtures and alternating controls. None justified a change to the shipped tuning or a new full qualification. M3 and independent blind inputs remain untested here.

## What the compiler proved

The [compiler change](https://github.com/mech-lang/mech/commit/e0339175ba) permits the existing dominating comparison pass on all vector phases when the configuration explicitly requests that scope. A unique incoming edge establishes an unsigned comparison. The proof may use its result in a dominated block if the operands are the same immutable values. It cannot assume that another memory load returns the same value or that an advanced index still fits. The [new loop test](../check22-relations/test.patch) checks both sides. There is no new function name, compressor parameter or fixture in this rule. The compiler adds five lines and removes three, the tests add 64, and runtime and compressor source are unchanged.

[The 84,000-sample profile](../../text-samples/README.md) identified three position checks in one loop. [The new code](../check22-relations/after.s) retains the initial check. The two reused Level 6 1 KiB cases took 0.8% and 2.5% less time, but both still lost and fresh 8 KiB regressed across the pass boundary. Keep this option off in the production config. [All 411 selected tests](../check22-relations/checks/rust.log) passed.

## What remains tied to one build

The current Level 6 config still targets a generated phase for scalar selects. The Level 12 config still includes build-specific profiles and scalar home numbers. None of the four policies tried without the Level 6 selector preserved the reference pass set. The only new win appeared on unchanged Level 12 code. The [conversion count](../BUILD-22-branches.md) separates 68 Level 6 rewrites in 31 phases from seven unchanged Level 12 rewrites in the same log.

## Reproduction and timing data

Run `python3 -B compare.py` in this directory and compare stdout to [totals.csv](totals.csv). Each of the five raw captures is replayed in a fresh directory. The script checks the manifest against its pin, compares the unchanged host components with the reference and requires a byte-identical replayed ledger. See [comparison reuse](../results22/README.md), [phase-wide selection](../results22-choices/README.md) and [branch controls](../results22-branches/README.md) for every fixture and control, CPU and elapsed times for both peers, thread counts and all changed verdicts. The [two rejected configurations](../declines22/) failed proof checks before timing. All screens ran on Apple M1, macOS 27.2.1, Apple Clang 17.0.0 and Rust 1.96.0-nightly. Mech used up to four threads for Level 6 and one for Level 12. C used one.

## Verification of the unchanged production settings

The [integrated compiler](https://github.com/mech-lang/mech/commit/f8ee48d4e1) contains the tested patch exactly, including the loop test. [Rebuilding](compiler22.sha256) with the original settings gave [byte-identical results](build-identity.txt) for both objects, the public header and the Rust wrapper in all three builds. They cover tuned, default and the alternative with a 130 maximum match, a 16 KiB window and its serial comparator. This comparison used the original checked object files from 17. The previous [alternate end-to-end run](../../../history-workers/proof-17/alttest17c.log) remains the execution reference. The production code did not need a second timing run.
