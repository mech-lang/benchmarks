# Standard MechDeflate archive with scaled ARM64 halfword addressing

The standard build script emitted archive `2844b25d54174eba6c999907065eb5a195f8dd26c7c5b69271de1a47941781ee` on the Apple M1.
The relocated C11 archive passed work and backing boundaries, denial and retry, and concurrent calls.
The Level 6 build selects scaled ARM64 halfword operands for doubled indices.
This removes the separate index addition where the address can use the operand scale.
The focused encoding checks covered enabled and disabled lowering, both operand orders,
positive and negative biases, and independent indices and non-halfword widths.
The Level 12 object is byte-identical to the previous production archive.
[Encoding test](doubled-indices.rs) · [Object comparisons](object-comparisons.txt)
All 186 direct Mech streams matched the frozen outputs and inflated independently.
[Compiler revision](https://github.com/mech-lang/mech/commit/ac1b677448a88266b25aa93598a5827a5a3906c8) ·
[Archive](mechdeflate-m1-scaled-halfword.tar.gz) · [Manifest](manifest.json) ·
[Consumer](consumer.stdout) · [Stack checks](stack-boundary.stdout)

The public C11 consumer used one spawned worker and the caller at 128 KiB.
Forcing the worker launch to fail exercised the serial retry. Both calls returned
the frozen stream. [Worker checks](worker-activation-and-fallback.json)

| Level | Direct fixtures | Batched fixtures | One-call Silesia | Silesia Mech / libdeflate |
| --- | ---: | ---: | ---: | ---: |
| 6 | 63/81 | 80/81 | 12/12 | 0.7651× |
| 12 | 70/81 | 77/81 | 12/12 | 0.8333× |

The fixture batches use all actor orders and both traversal directions.
The direct screen measures one call for each actor and fixture. Its results
are included alongside both balanced fixture traversals. All raw results
are retained, including any losses.
[Results](summary.json) · [Level 6 direct](level6-direct.json.gz) ·
[Level 12 direct](level12-direct.json.gz) · [Level 6 candidate screen](screen-level6-summary.json.gz)

A Level 12 cursor change lost a fixture win and left the two short text cases slower than
libdeflate in both orders. The production archive keeps the published Level 12 encoder.
[Level 12 cursor results](level12-cursor-screen-summary.json.gz)

The Level 6 diagnostic link won 81 fixtures in both orders. The standard archive won
80 in the same balanced test format. Its remaining fixture was the natural 8 KiB
prefix. In reverse order, the previous archive took 1.0735× libdeflate time and
the new archive took 1.0362×. The standard archive also ran all 12 Silesia files at both levels
through the C11 interface.
[Standard comparisons](summary.json) · [Diagnostic comparisons](screen-level6-summary.json.gz)

Enabling the halfword rule in the Level 12 configuration left the two short text
fixtures about 4.5–5.1% slower than libdeflate in the focused comparison.
[Level 12 halfword results](level12-scaled-screen-summary.json.gz)

## Rebuild

Run `bash rebuild.sh /path/to/mech /path/to/new/package` using the pinned compiler checkout,
Rust toolchain and cached Cargo dependencies. The command checks the emitted program objects
and the rebuilt package manifest. The observation scripts record the M1 runner paths.
