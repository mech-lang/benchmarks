# Standard archive with parallel Level 6 indexed history

The standard build script emitted archive `d7353fcb1cb68cbfd103389cab6aaedec1cd275fd1f41d26641c6e51f4456c08` on M1.
The relocated C11 archive passed work and backing boundaries, denial and retry, and concurrent calls.
The checked Level 6 native stack was 57,568 bytes against the 65,536-byte ceiling.
The Level 12 program object matched the preceding archive byte for byte.
All 186 Mech streams matched the frozen outputs and inflated independently.
[Compiler revision](https://github.com/mech-lang/mech/commit/767fda2febab55965cd9354d035fe3156ea38837) ·
[Archive](mechdeflate-m1-striped.tar.gz) · [Manifest](manifest.json) ·
[Consumer](consumer.stdout) · [Stack checks](stack-boundary.stdout)

The public C11 actor completed the 1 MiB natural input with three spawned workers and the calling
thread. Inducing each worker launch to fail in turn exercised the serial retry.
All four calls returned the frozen stream. [Worker checks](worker-activation-and-fallback.json)

| Level | Direct fixtures | Batched fixtures | One-call Silesia | Silesia Mech / libdeflate |
| --- | ---: | ---: | ---: | ---: |
| 6 | 63/81 | 80/81 | 12/12 | 0.7681× |
| 12 | 66/81 | 75/81 | 12/12 | 0.8339× |

The fixture batch comparison ran both archives and libdeflate in all actor orders and in forward
and reverse traversal. Level 6 recovered 1 MiB at 0.920× and 0.931× libdeflate’s time.
The 128 KiB natural fixture split across the two orders. Level 12 won all four paired x-ray calls
with medians of 344.028 ms and 344.844 ms for Mech and libdeflate. The two 1 KiB text inputs remain
about 4–6% slower. [Remaining fixture cases](summary.json) · [Level 6 direct](level6-direct.json.gz) ·
[Level 12 direct](level12-direct.json.gz) · [X-ray samples](level12-xray-paired.json.gz)

The 8 KiB Level 6 sample recorded 330 of 590 invocation samples in the medium matcher.
A separate Cranelift instruction test removes one address instruction for the profiled doubled
index shapes with nonnegative biases. The instruction change has yet to run in the archive.
[Mech profile](level6-natural-8k-mech.sample.gz) · [libdeflate profile](level6-natural-8k-libdeflate.sample.gz) ·
[Instruction tests](doubled-index-instructions.txt)

## Rebuild

Run `bash rebuild.sh /path/to/mech /path/to/new/package` with the pinned compiler checkout,
Rust toolchain and cached Cargo dependencies. The command checks the emitted objects and local
package manifest. The shell and Python observation scripts record the M1 runner paths.
