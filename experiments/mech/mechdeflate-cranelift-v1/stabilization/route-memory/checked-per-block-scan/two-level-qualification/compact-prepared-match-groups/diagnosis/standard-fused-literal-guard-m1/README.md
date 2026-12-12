# Fused scalar literal guard candidate assessment

The Apple M1 build emitted one C11 static archive with Level 6 and Level 12.
The archive SHA-256 is `a647666046ba0a57c4016c84195e24c337e318a471b95f26f5840d370933d895`.
The Level 12 object matches the selected diagnostic object byte for byte.
[Object comparisons](object-comparisons.txt)
[Archive](mechdeflate-m1-fused-literal-guard-candidate.tar.gz) · [Manifest](manifest.json) · [Base compiler revision](https://github.com/mech-lang/mech/commit/ba803c40e019ea5288678c3e44e193d784ee5e2e)

Level 12 issues the dense prefetch after the next bounded selector and the current write are available. Its grouped tally uses paired vector chunks under the existing span and tag checks. The checked literal span covers all byte indexes, so the scalar path checks the word tag and width together before reading its cost. The Level 6 source assembly matches the preceding release. Both levels use Cranelift.
[Compiler patch](source.patch.gz) · [Selected build settings](selected-compiler.mcfg.gz)

| Level | Fixtures won in both warmed traversals | Direct Silesia wins | Total Silesia Mech / libdeflate |
| --- | ---: | ---: | ---: |
| 6 | 80/81 | 12/12 | 0.7685× |
| 12 | 81/81 | 11/12 | 0.8340× |

The fixture runs warm all actors and use all actor-slot orders in each traversal. The direct comparison records one call per actor and case. All 186 Mech streams match the frozen reference streams and inflate independently.
[Full timings](timings.md) · [CSV](timings.csv) · [Results](summary.json)

The relocated archive passed the C11 consumer, denial and retry, bounded concurrency, stack, and worker launch and fallback checks.
[Consumer](consumer.stdout) · [Concurrency](bounded.stdout) · [Stack](stack-boundary.stdout) · [Worker activity](worker-activation-and-fallback.json)

Run `bash rebuild.sh /path/to/mech-checkout /path/to/new/package` with a clean checkout of the pinned base revision and the pinned Rust toolchain.
[Rebuild script](rebuild.sh) · [Artifact checksums](package-files.sha256)
