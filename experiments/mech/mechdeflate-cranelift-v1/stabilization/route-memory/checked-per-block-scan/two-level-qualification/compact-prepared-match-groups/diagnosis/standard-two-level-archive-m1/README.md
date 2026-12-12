# Standard two-level archive on M1

The standard build script emitted the two-level static archive from Mech compiler revision
`1a93564ebb02773156997644e9961456cd512cd7` with the scaled-address and fresh-owner-count changes.
Both generated program objects are byte-identical to the checked objects in the previous candidate.
The Rust compiler and runtime build used the pinned host toolchain. Mech emitted both encoder objects through Cranelift.

The relocated archive passed the C11 consumer, resource boundaries, denial and retry, and concurrent calls.
All 186 measured Mech streams matched the appropriate frozen output and independently inflated.
Level 6 Silesia emitted 67,509,984 bytes from either implementation. Level 6 fixtures emitted
2,555,263 bytes from Mech and 2,555,922 bytes from libdeflate. Level 12 streams matched libdeflate byte for byte.

[Relocated archive](mechdeflate-m1-standard.tar.gz) · [Rebuild](rebuild.sh) ·
[Source patch](scaled-addresses.patch.gz) · [Package manifest](manifest.json) ·
[Consumer](consumer.stdout) · [Native stack](stack-boundary.stdout) · [Concurrent calls](bounded.stdout)

## Direct comparison

Each implementation compressed each fixture and file once. The harness alternated actor order and
checked each raw output outside the timed interval. Times are sums of observed elapsed times.

| Level | Suite | Wins | Mech s | libdeflate s | Mech / libdeflate |
| --- | --- | ---: | ---: | ---: | ---: |
| 6 | fixtures | 62/81 | 0.030590 | 0.049387 | 0.6194× |
| 6 | silesia | 12/12 | 1.608453 | 1.950616 | 0.8246× |
| 12 | fixtures | 67/81 | 0.363610 | 0.505302 | 0.7196× |
| 12 | silesia | 11/12 | 29.129371 | 34.847245 | 0.8359× |

[Level 6 samples](level6-direct.json.gz) · [Level 12 samples](level12-direct.json.gz)

Level 12 x-ray took 359.923 ms from Mech and 359.420 ms from libdeflate. The prior paired x-ray
screen used the identical generated Level 12 object and measured a 0.38% median advantage.

## Fixtures in both traversal orders

This three-actor comparison measured the pinned libdeflate reference, the preceding archive, and
this standard archive. It used warmups, all actor orders, and forward and reverse traversal.
A win requires Mech to be faster in both directions. The release goal is 81/81 at each level.

| Level | Preceding archive | Standard archive |
| --- | ---: | ---: |
| 6 | 79/81 | 79/81 |
| 12 | 75/81 | 75/81 |

[All observations and remaining cases](summary.json) · [Level 6 timings](level6-batched-summary.json.gz) · [Level 12 timings](level12-batched-summary.json.gz)

## Reproduce

Run `bash rebuild.sh /path/to/clean/mech /path/to/new/package` with the pinned Rust toolchain and its Cargo dependencies cached. The command applies the patch to the supplied checkout, builds the compiler, and emits through the standard library script. It checks both generated program object hashes and the rebuilt package's own manifest. The packaged archive hash above identifies the measured binary. It includes the host runtime, whose build identity can vary with toolchain and checkout path.

The benchmark command records use the M1 runner's local paths. Their inputs and actor order are in the timing files and the preceding [public replay instructions](../../README.md).
