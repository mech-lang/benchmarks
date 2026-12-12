# Standard MechDeflate archive with the terminal slide optimization

The standard build script emitted archive `d28753ed1702a2d0ccb1debf485226c7caa40605c7cb69667828355dded788cf` on the Apple M1.
The relocated C11 archive passed work and backing boundaries, denial and retry, and concurrent calls.
Its checked stack limits measure 57,568 bytes at Level 6 and 11,616 bytes at Level 12.
The Level 12 match finder and cost solver retain the published machine code.
The new entry avoids rebasing the 512 KiB table when fewer than five bytes
remain at a window boundary. [Phase identities](phase-code-identities.json)
All 186 direct Mech streams matched the frozen outputs and inflated independently.
[Compiler revision](https://github.com/mech-lang/mech/commit/b4d1da63ecf6dfdf0402c54922ef4671a3fb7581) ·
[Archive](mechdeflate-m1-terminal-slide.tar.gz) · [Manifest](manifest.json) ·
[Consumer](consumer.stdout) · [Stack checks](stack-boundary.stdout)

The public C11 consumer used one spawned worker and the caller at 128 KiB.
Forcing the worker launch to fail exercised the serial retry. Both calls returned
the frozen stream. [Worker checks](worker-activation-and-fallback.json)

| Level | Direct fixtures | Batched fixtures | One-call Silesia | Silesia Mech / libdeflate |
| --- | ---: | ---: | ---: | ---: |
| 6 | 66/81 | 80/81 | 12/12 | 0.7680× |
| 12 | 67/81 | 79/81 | 12/12 | 0.8334× |

The fixture batches use all actor orders and both traversal directions.
The direct screen measures one call for each actor and fixture. Its results
are included alongside both balanced fixture traversals. All raw results
are retained, including any losses.
[Results](summary.json) · [Level 6 direct](level6-direct.json.gz) ·
[Level 12 direct](level12-direct.json.gz) · [Paired Silesia controls](paired-silesia-focus.json.gz)

The only Level 6 batched loss was the natural 8 KiB fixture in reverse
traversal at 1.0123× libdeflate's time. Level 12 lost each of the two identical
1 KiB text inputs in both directions. Level 12 won every other fixture in both
directions. Ten additional boundary inputs produced the same stream as the
preceding archive, including four, five and six bytes after a window slide.
[Boundary correctness](slide-boundary-streams.json)

## Rebuild

Run `bash rebuild.sh /path/to/mech /path/to/new/package` using the pinned compiler checkout,
Rust toolchain and cached Cargo dependencies. The command checks the emitted program objects
and the rebuilt package manifest. The observation scripts record the M1 runner paths.
