# Level 12 fused literal byte guard

The checked compiler moved the minimum literal price span check to append-loop entry.
On the scalar literal route, a single packed-word test covers the empty selector
and the 8-bit cost index. Wider headers and matches return to the original checked
visit before the candidate reads a cost or writes an append. The register profile
retained weights for 289 blocks and the block layout transferred 54 of 58 native
entries. [Compiler change](fused-byte-guard.patch.gz) ·
[Register mapping](register-mapping.json) · [Layout mapping](layout-mapping.json)

The public C11 diagnostic archive retained the Level 6 program object and all 612
runtime and allocator members of the published adaptive archive. The C11 consumer
passed work, backing, denial and retry checks. Its Level 12 checked stack measured
11,552 bytes. Mech's streams matched the frozen outputs on the eight-fixture screen
and three Silesia files. Every observation independently inflated.
[Archive identities](archive-identities.json) · [Resource report](checked-resources.json.gz)

The timed fixture comparison exercised both traversal directions and all actor orders
against pinned libdeflate. Ratios are Mech time divided by libdeflate time.

| Input | Published forward | Candidate forward | Published reverse | Candidate reverse |
| --- | ---: | ---: | ---: | ---: |
| 16384-distribution-change | 1.0189× | 0.9972× | 0.9715× | 0.9852× |
| prefix-random-4096 | 0.9565× | 0.8856× | 0.9932× | 0.8969× |
| prefix-natural-1024 | 1.0470× | 1.0480× | 1.0471× | 1.0520× |
| reymont-prefix-1024 | 1.0472× | 1.0515× | 1.0480× | 1.0523× |

The candidate won x-ray, mr and sao in the Silesia screen. Its times on those files
were 0.23%, 0.11% and 0.50% higher than the published archive's times. Keep the
published archive as the current release while working on the remaining Level 12
fixture losses. [Fixture summary](fixtures-summary.json) ·
[Forward runs](fixtures-forward.jsonl.gz) · [Reverse runs](fixtures-reverse.jsonl.gz) ·
[Silesia controls](silesia-paired.json.gz)
