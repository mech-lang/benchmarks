# Standard MechDeflate archive with checked byte scan and stable costs

The Apple M1 build emitted one C11 static archive with Level 6 and Level 12.
The archive SHA-256 is `af328169fa9ede9fa22b7942eedf2c8db297627606254c6eb2c871c417b87c85`.
The Level 12 object matches the focused candidate byte for byte. Both levels
use the new checked scatter code. Level 6 uses the same assembled Mech source.
[Object comparisons](object-comparisons.txt)
[Archive](mechdeflate-m1-checked-scan-stable-cost.tar.gz) · [Manifest](manifest.json) · [Compiler revision](https://github.com/mech-lang/mech/commit/ba803c40e019ea5288678c3e44e193d784ee5e2e)

The checked byte scan carries its memory address through the grouped loop
and preserves read and store order for overlapping views. The Level 12
matcher shares one checked literal read between block sampling and the
match cache. An unchanged cost model can stop a redundant pass on blocks
of at least 4 KiB. Both levels use Cranelift.
[Compiler patch](source.patch.gz) · [Phase correspondence](shared-literal-matcher-edge-correspondence.json)

| Level | Fixtures won in both traversals | Direct Silesia wins | Total Silesia Mech / libdeflate |
| --- | ---: | ---: | ---: |
| 6 | 81/81 | 12/12 | 0.7645× |
| 12 | 81/81 | 11/12 | 0.8120× |

The fixture runs warm all actors and use all actor-slot orders in each
traversal. The direct comparison records one call per actor and case.
All 186 direct Mech streams match the frozen outputs and inflate independently.
The result files preserve every observed loss and the closest margins.
[Results](summary.json) · [Level 6 direct](level6-direct.json.gz) · [Level 12 direct](level12-direct.json.gz)

The relocated archive passed the public consumer, denial and retry, bounded
concurrency, stack, and worker launch and fallback checks.
[Consumer](consumer.stdout) · [Concurrency](bounded.stdout) · [Stack](stack-boundary.stdout) · [Worker activity](worker-activation-and-fallback.json)

Run `bash rebuild.sh /path/to/mech /path/to/new/package` at the pinned
compiler revision using the cached dependencies and pinned Rust toolchain.
[Rebuild script](rebuild.sh) · [Artifact checksums](package-files.sha256)
