# Checked snapshot replay on Apple M1

The [runtime change](https://github.com/mech-lang/mech/commit/ac3dea0337381ef86950e9ea2b54c58ccf84f0bd) restores the existing exact-input snapshot for fixed numeric transformations in production byte invocations. The selected work already covers snapshot initialization, comparisons and copies. The invocation reserves space before allocating. A required allocation can reclaim that space. Discard clears the snapshot and releases the charge.

This is a diagnostic link of the runtime with the two program objects from the [checked work-sums package](../checked-work-sums/README.md). The [C11 consumer](consumer-cache.out) returned the same work and memory boundaries as the prior package for both levels. Level 12 imports the snapshot helper at two sites. Level 6 has no such import. No new production archive is claimed here.

| Level 12 | Elapsed wins | Mech s | libdeflate s | Elapsed ratio | Thread CPU ratio |
| --- | ---: | ---: | ---: | ---: | ---: |
| Fixtures | 66/81 | 0.364671 | 0.505920 | 0.7208× | 0.7208× |
| Silesia | 11/12 | 28.391758 | 33.837576 | 0.8391× | 0.8391× |

Each pair was measured once, alternating which implementation ran first. Ratios divide Mech time by libdeflate time. All 93 streams matched the reference and the frozen Level 12 outputs, and inflated independently. The only Silesia loss was x-ray at 1.0617× elapsed time. The runs happened at different times and include scheduling variation. This single pass does not establish a stable improvement over the previous archive.

The [210 focused checks](tests) were compiled against staged sources. Every changed file was compared byte for byte with the release checkout before committing. The two new tests cover refusal, retry, successful replay, invalidation and eviction when an owner needs the space.

[Complete observations](cache-12.json) · [Linked identities](bindings.json) · [Build log](cache.log)

Run [cache-replay.sh](cache-replay.sh) from this directory with absolute paths to the extracted prior package, its extracted oracles directory, the recovered public reference tree with restored local fixture paths, the compiler checkout at the recorded revision, and a fresh result directory. Use the pinned dependencies and toolchain on Apple arm64.
