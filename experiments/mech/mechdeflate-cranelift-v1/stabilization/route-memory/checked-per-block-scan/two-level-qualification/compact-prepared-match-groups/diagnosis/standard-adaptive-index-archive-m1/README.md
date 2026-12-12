# Standard archive with adaptive Level 6 indexed history

The standard build script emitted archive `7e27ed04e47be3fc0b82b37bf04214c79bc5d3d6675c1e4b4fc84a3e82394e15` on the Apple M1.
The relocated C11 archive passed work and backing boundaries, denial and retry, and concurrent calls.
Its checked stack limits measure 57,568 bytes at Level 6 and 11,552 bytes at Level 12.
The Level 12 program object is byte-identical to the preceding archive.
All 186 direct Mech streams matched the frozen outputs and inflated independently.
[Compiler revision](https://github.com/mech-lang/mech/commit/8f5564255142d7666ba1c150bd68c73920606f3e) ·
[Archive](mechdeflate-m1-adaptive.tar.gz) · [Manifest](manifest.json) ·
[Consumer](consumer.stdout) · [Stack checks](stack-boundary.stdout)

The public C11 consumer used one spawned worker and the caller at 128 KiB.
Forcing the worker launch to fail exercised the serial retry. Both calls returned
the frozen stream. [Worker checks](worker-activation-and-fallback.json)

| Level | Direct fixtures | Batched fixtures | One-call Silesia | Silesia Mech / libdeflate |
| --- | ---: | ---: | ---: | ---: |
| 6 | 64/81 | 81/81 | 12/12 | 0.7702× |
| 12 | 67/81 | 75/81 | 12/12 | 0.8331× |

The fixture batches use all actor orders and both traversal directions.
Level 6 won the natural 128 KiB fixture at 0.9602× and 0.9496× libdeflate's time.
The direct screen measures one call for each actor and fixture. Its results are included
alongside both batched traversals.
[Results](summary.json) · [Level 6 direct](level6-direct.json.gz) · [Level 12 direct](level12-direct.json.gz)

Level 12 lost six fixtures in either or both traversals. The two 1 KiB text fixtures
contain the same input bytes and remained 4.2% to 4.8% slower.
On x-ray the direct call took 343.876 ms for Mech and 345.313 ms for libdeflate.

## Rebuild

Run `bash rebuild.sh /path/to/mech /path/to/new/package` using the pinned compiler checkout,
Rust toolchain and cached Cargo dependencies. The command checks the emitted program objects
and the rebuilt package manifest. The observation scripts record the M1 runner paths.
