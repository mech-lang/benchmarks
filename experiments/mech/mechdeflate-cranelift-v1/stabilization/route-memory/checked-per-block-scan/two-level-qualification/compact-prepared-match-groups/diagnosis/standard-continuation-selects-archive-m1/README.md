# Standard MechDeflate archive with deferred carry and scalar selects

The standard build script emitted archive `338af752aa6b66a7470ad3b903549eb5a92924596b319dc2612609b472eaf1a4` on Apple M1.
The relocated C11 archive passed work, backing, stack, retry and concurrent invocation checks.
The Level 6 compiler applies the existing scalar select pass to the medium match phase.
The Level 12 encoder builds the next block's scratch rows only when another block follows.
The Level 12 match finder and cost solver retain their previous machine code.
[Compiler revision](https://github.com/mech-lang/mech/commit/b0be4f664728d62deb7168da822dfee0a05b9d85) ·
[Archive](mechdeflate-m1-continuation-selects.tar.gz) · [Manifest](manifest.json) ·
[Phase identities](unchanged-level12-phases.json) · [Consumer](consumer.stdout)

All 186 direct Mech streams matched the frozen outputs and independently inflated.
The public consumer used one spawned worker and the caller at 128 KiB.
Forcing the launch to fail exercised the serial retry with the same stream.
[Worker checks](worker-activation-and-fallback.json) · [Stack checks](stack-boundary.stdout)

| Level | Direct fixtures | Batched fixtures | One-call Silesia | Silesia Mech / libdeflate |
| --- | ---: | ---: | ---: | ---: |
| 6 | 66/81 | 81/81 | 12/12 | 0.7689× |
| 12 | 67/81 | 78/81 | 12/12 | 0.8336× |

The fixture batches use all actor orders and both traversal directions.
The direct comparison records one timed call per actor and case.
The raw files retain every observation, including losses.
[Results](summary.json) · [Level 6 diagnostic](level6-selects-summary.json.gz) ·
[Level 12 diagnostic](level12-continuation-summary.json.gz)

Separate tests kept the predecessor shortcut and literal sharing measurements for reference.
[Predecessor run](level6-predecessors-summary.json.gz) ·
[Shared literal run](level12-shared-literal-summary.json.gz)

## Rebuild

Run `bash rebuild.sh /path/to/mech /path/to/new/package` using the pinned compiler checkout,
Rust toolchain and cached Cargo dependencies. The command checks the emitted program objects
and the rebuilt package manifest. The observation scripts record the M1 runner paths.
