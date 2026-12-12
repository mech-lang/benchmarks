# Two-level archive with scaled addresses and owner-count folds

This Apple M1 candidate uses the two checked Cranelift program objects and the published public C11 runtime. The archive member census verified all 612 runtime and allocator members byte for byte. The relocated C11 consumer, work and backing boundaries, denial and retry, concurrent calls, and native stack checks passed. [Candidate archive](mechdeflate-m1-candidate.tar.gz) · [Member checks](member-checks.json) · [Consumer](consumer.stdout) · [Concurrent calls](bounded.stdout) · [Stack checks](stack-boundary.stdout)

The Level 6 object enables scaled dictionary addressing and folds proved fresh owner counts. Level 12 enables scaled addressing. The isolated full host compiler build was killed in its Rust math crate. The candidate used the checked objects produced earlier by the compiler and the same libtool assembly as the public archive. [Rebuild settings and inputs](relink-manifest.json) · [Relink command](relink-checked.sh) · [Compiler change](scaled-addresses.patch.gz) · [Level 6 report](level6-compiler-report.json.gz) · [Level 12 report](level12-compiler-report.json.gz)

## One-call comparison

The pinned reference and new archive each compressed all 81 fixtures and 12 Silesia files at both levels. All streams matched the frozen digests and independently inflated. Absolute times below sum the observed elapsed times.

| Level | Suite | Wins | Mech s | libdeflate s | Mech / libdeflate |
| --- | --- | ---: | ---: | ---: | ---: |
| 6 | fixtures | 64/81 | 0.038324 | 0.055929 | 0.6852× |
| 6 | silesia | 12/12 | 1.438212 | 1.881324 | 0.7645× |
| 12 | fixtures | 65/81 | 0.349727 | 0.487641 | 0.7172× |
| 12 | silesia | 12/12 | 27.936016 | 33.529869 | 0.8332× |

[Level 6 timings](level6-direct.json.gz) · [Level 12 timings](level12-direct.json.gz)

## Batched fixtures

The published and candidate archives ran with pinned libdeflate in the same invocation schedule. Each fixture used all actor orders and both traversal directions. The count requires a win in both traversals.

| Level | Published archive | Candidate archive |
| --- | ---: | ---: |
| 6 | 76/81 | 78/81 |
| 12 | 76/81 | 76/81 |

The separate paired Level 12 x-ray screen used a warmup and four timed calls. The candidate median was 343.869 ms versus 345.164 ms for libdeflate. [Level 6 forward](level6-batched-forward.json.gz) · [Level 6 reverse](level6-batched-reverse.json.gz) · [Level 12 forward](level12-batched-forward.jsonl.gz) · [Level 12 reverse](level12-batched-reverse.jsonl.gz) · [X-ray observations](level12-x-ray-matched.json.gz)
