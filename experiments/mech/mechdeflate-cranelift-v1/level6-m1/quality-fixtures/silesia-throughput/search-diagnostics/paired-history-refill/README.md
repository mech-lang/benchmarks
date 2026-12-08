# Level 6 M1 packed long-match history

The experimental layout packs two ordered distances into each long-match history entry. The short-match heads and links still occupy one halfword per entry. The two rows use 640 KiB together, up from 384 KiB.

The Cranelift refill reproduced the sequential history at 294,908 positions across three epochs in each input shape. The checks included the seed at position zero, dense hash collisions, and random bytes. The prepared search returned the same first eligible match, capped width, depth, and next position as the sequential oracle for every sampled query.

| File | Qualified refill | Packed refill | Single-link probe | Two-link probe | Queries checked | Link loads skipped |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| mr | 0.965 ns/position | 1.684 ns/position | 20.93 ns/query | 12.70 ns/query | 17,260 | 81,794 of 172,273 |
| x-ray | 1.071 ns/position | 1.480 ns/position | 4.50 ns/query | 4.35 ns/query | 2,445 | 2,330 of 6,205 |
| mozilla | 0.933 ns/position | 1.284 ns/position | 22.55 ns/query | 14.71 ns/query | 8,352 | 46,476 of 97,118 |
| webster | 0.918 ns/position | 1.194 ns/position | 11.43 ns/query | 8.43 ns/query | 15,291 | 43,376 of 96,001 |

The refill timings use twelve 16 KiB ranges with warmup and six actor orders. The probe timings use queries derived from six prepared 64 KiB input windows. Each query follows an initial match between four and seven bytes with a live indexed suffix and a live successor. The kernels were timed independently of compression.

Re-emitting all five prototypes with the pinned Cranelift driver reproduced their native bytes.

[Refill timings and checks](refill-observations.json) · [Grouped refill timings and checks](grouped-refill-observations.json) · [Probe timings and checks](probe-observations.json)

[Kernel sources and inputs](native-inputs.tar.gz) · [Replay hashes](kernel-replay.json) · [Matched encoder timing](../suffix-distance-skip/README.md)
