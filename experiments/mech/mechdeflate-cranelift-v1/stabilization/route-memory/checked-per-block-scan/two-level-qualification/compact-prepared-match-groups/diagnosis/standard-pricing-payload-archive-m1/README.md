# Standard MechDeflate archive with checked pricing and payload forwarding

The Apple M1 build emitted one C11 static archive with Level 6 and Level 12.
The archive SHA-256 is `bb8ef5fc79cec46e8449287f14f9b03d2d0e2d6a8d01e51c19734e67aaa996e0`.
The Level 12 object matches the checked candidate byte for byte. The Level 6
object matches every Mach-O section and relocation. The exported program
descriptor uses the library-specific name.
[Object comparisons](object-comparisons.txt) · [Level 6 symbol record](level6-object-comparison.json)
[Archive](mechdeflate-m1-pricing-payload.tar.gz) · [Manifest](manifest.json) · [Compiler revision](https://github.com/mech-lang/mech/commit/9637b30a341a1391f1269c11d2cbc5bd83668a6d)

The Level 12 encoder defers literal pricing until the fixed-path price is known.
The Huffman writer uses scalar bit reversal with the same codes.
The Level 12 payload loop carries its current output when there are no complete
bytes to append. The compiler checks the bit reversal and the unchanged output
lanes. Both levels use Cranelift.
[Compiler patch](source.patch.gz) · [Bit equivalence](reversal-equivalence.json) · [Payload counts](payload-zero-appends.json)

| Level | Fixtures won in both traversals | Direct Silesia wins | Total Silesia Mech / libdeflate |
| --- | ---: | ---: | ---: |
| 6 | 81/81 | 12/12 | 0.7678× |
| 12 | 80/81 | 12/12 | 0.8308× |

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
