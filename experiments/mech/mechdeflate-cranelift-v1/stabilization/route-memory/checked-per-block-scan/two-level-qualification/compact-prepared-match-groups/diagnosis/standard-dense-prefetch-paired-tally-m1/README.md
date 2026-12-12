# Dense prefetch and paired tallies candidate assessment

The Apple M1 build emitted one C11 static archive with Level 6 and Level 12.
The archive SHA-256 is `61b56c21c77e893cdc07e6c2f27a9060d5a0d759716bf740ef660bc33444bb45`.
The Level 12 object matches the selected diagnostic object byte for byte.
[Object comparisons](object-comparisons.txt)
[Archive](mechdeflate-m1-dense-prefetch-paired-tally-candidate.tar.gz) · [Manifest](manifest.json) · [Base compiler revision](https://github.com/mech-lang/mech/commit/ba803c40e019ea5288678c3e44e193d784ee5e2e)

Level 12 issues the dense prefetch after the next bounded selector and the current write are available. Its grouped tally uses paired vector chunks under the existing span and tag checks. The Level 6 source assembly matches the preceding release. Both levels use Cranelift.
[Compiler patch](source.patch.gz) · [Selected build settings](selected-compiler.mcfg.gz)

| Level | Fixtures won in both warmed traversals | Direct Silesia wins | Total Silesia Mech / libdeflate |
| --- | ---: | ---: | ---: |
| 6 | 81/81 | 12/12 | 0.7699× |
| 12 | 80/81 | 12/12 | 0.8331× |

The fixture runs warm all actors and use all actor-slot orders in each traversal. The direct comparison records one call per actor and case. All 186 Mech streams match the frozen reference streams and inflate independently.
[Full timings](timings.md) · [CSV](timings.csv) · [Results](summary.json)

The relocated archive passed the C11 consumer, denial and retry, bounded concurrency, stack, and worker launch and fallback checks.
[Consumer](consumer.stdout) · [Concurrency](bounded.stdout) · [Stack](stack-boundary.stdout) · [Worker activity](worker-activation-and-fallback.json)

Run `bash rebuild.sh /path/to/mech-checkout /path/to/new/package` with a clean checkout of the pinned base revision and the pinned Rust toolchain.
[Rebuild script](rebuild.sh) · [Artifact checksums](package-files.sha256)
