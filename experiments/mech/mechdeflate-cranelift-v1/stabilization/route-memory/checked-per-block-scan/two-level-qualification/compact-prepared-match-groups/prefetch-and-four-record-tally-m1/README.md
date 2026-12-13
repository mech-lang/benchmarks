# Standard MechDeflate archive with the rebased literal tally

The Apple M1 build emitted one C11 static archive with Level 6 and Level 12.
The archive SHA-256 is `c4d57e7ee623b68081fa1ab8f80e383577f6df03bb5d5344ad57fc82ffa2b3e2`.
The Level 12 object matches the selected diagnostic object byte for byte.
[Object comparisons](object-comparisons.txt)
[Archive](mechdeflate-m1-prefetch-with-four-record-tally.tar.gz) · [Manifest](manifest.json) · [Compiler revision](https://github.com/mech-lang/mech/commit/f59ed5bab4a6aa7772cf61d42ea0f1008f548de1)

The scalar literal tally computes the checked node base on entry and carries a descending index. The fallback uses the original logical cursor. The dense matcher prefetch uses the next available selector. Mixed tally visits use four-record groups. The fused literal guard preserves the checked input bounds. The Level 6 assembly matches the preceding release.
[Compiler patch](source.patch.gz) · [Selected build log](selected-compile.log.gz)

| Level | Fixtures won in both warmed traversals | Direct Silesia wins | Total Silesia Mech / libdeflate |
| --- | ---: | ---: | ---: |
| 6 | 81/81 | 12/12 | 0.7704× |
| 12 | 81/81 | 12/12 | 0.8326× |

The fixture runs warm all actors and use all actor-slot orders in each traversal. The direct comparison records one call per actor and case. All 186 Mech streams match the frozen reference streams and inflate independently.
[Full timings](timings.md) · [CSV](timings.csv) · [Results](summary.json)

A separate matched Level 12 x-ray comparison used the verified eight-record tally object and a diagnostic link of the selected four-record tally object. It warmed each actor and measured both actor slots with the archive order reversed. These rows preserve the absolute wall times, thread CPU times and stream digests.
[Matched x-ray measurements](focused-paired-x-ray.json)

The relocated archive passed the C11 consumer, denial and retry, bounded concurrency, stack, and worker launch and fallback checks.
[Consumer](consumer.stdout) · [Concurrency](bounded.stdout) · [Stack](stack-boundary.stdout) · [Worker activity](worker-activation-and-fallback.json)

Run `bash rebuild.sh /path/to/mech-checkout /path/to/new/package` with the pinned compiler revision and the pinned Rust toolchain.
[Rebuild script](rebuild.sh) · [Artifact checksums](package-files.sha256)
