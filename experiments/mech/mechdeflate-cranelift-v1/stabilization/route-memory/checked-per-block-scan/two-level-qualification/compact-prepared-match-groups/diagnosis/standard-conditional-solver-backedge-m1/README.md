# Conditional solver backedge candidate assessment

The Apple M1 build emitted one C11 static archive with Level 6 and Level 12.
The archive SHA-256 is `2a58be94fa154f123f4c48a9edf03b7782478549f9c9c38667746d25d1b11b0d`.
The Level 12 object matches the selected diagnostic object byte for byte.
[Object comparisons](object-comparisons.txt)
[Archive](mechdeflate-m1-conditional-solver-backedge-candidate.tar.gz) · [Manifest](manifest.json) · [Base compiler revision](https://github.com/mech-lang/mech/commit/ba803c40e019ea5288678c3e44e193d784ee5e2e)

Level 12 issues the dense prefetch after the next bounded selector and the current write are available. Its grouped tally uses paired vector chunks under the existing span and tag checks. The checked literal span covers all byte indexes, so the scalar path checks the word tag and width together before reading its cost. Cranelift emits the solver backedge as a conditional branch and preserves the original exit. The Level 6 source assembly matches the preceding release.
[Compiler patch](source.patch.gz) · [Selected build settings](selected-compiler.mcfg.gz) · [Historical and current code identities](winning-code-transfer.json) · [Cranelift layout tests](cranelift-tests.stdout)

| Level | Fixtures won in both warmed traversals | Direct Silesia wins | Total Silesia Mech / libdeflate |
| --- | ---: | ---: | ---: |
| 6 | 81/81 | 12/12 | 0.7763× |
| 12 | 80/81 | 11/12 | 0.8224× |

The fixture runs warm all actors and use all actor-slot orders in each traversal. The direct comparison records one call per actor and case. All 186 Mech streams match the frozen reference streams and inflate independently.
[Full timings](timings.md) · [CSV](timings.csv) · [Results](summary.json)

A separate matched Level 12 x-ray comparison used the preceding fused-guard archive and the new archive. It warmed each archive once, then measured both in each actor slot with the archive order reversed. The matched rows preserve the absolute wall times, thread CPU times and stream digests.
[Matched x-ray measurements](paired-x-ray.json)

The relocated archive passed the C11 consumer, denial and retry, bounded concurrency, stack, and worker launch and fallback checks.
[Consumer](consumer.stdout) · [Concurrency](bounded.stdout) · [Stack](stack-boundary.stdout) · [Worker activity](worker-activation-and-fallback.json)

Run `bash rebuild.sh /path/to/mech-checkout /path/to/new/package` with a clean checkout of the pinned base revision and the pinned Rust toolchain.
[Rebuild script](rebuild.sh) · [Artifact checksums](package-files.sha256)
