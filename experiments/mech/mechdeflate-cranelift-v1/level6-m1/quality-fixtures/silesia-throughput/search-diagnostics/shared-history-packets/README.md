# Level 6 history checkpoints and literal coverage on Apple M1

The shallow C parser with match rewriting produced 3,813,203 extra
bits across Silesia before byte padding. Literal coding accounts for
2,345,691 bits or 61.5% of that difference.
Length coding adds 748,220 bits, distance coding adds
715,020, and headers and block ends account for 4,272.
The instrumented encoders reproduced the previous compressed streams
byte for byte. The bit counts sum to the actual encoded sizes with
at most seven padding bits on each file.
[Bit accounting](measure-bits.py) · [Previous size and timing run](../suffix-pairs/README.md)

## Exact search and writer

The checkpoint index saves one complete predecessor packet when a new
group starts. Reads enter the partial group at its current length and
refill full groups in the original order. The epoch trial converts
saved positions when reloading a packet whose anchor is in the previous
32 KiB epoch. All three C variants reproduced every pinned fixture and
Silesia stream. The five-file timing screen compared them with the C
worker that saves a packet at every position.
[Builders](build.py) · [Stream verification](verify-diagnostic.py)

The Mech variants combine the Huffman length and distance records in a
single lookup. Both workers reproduced all 81 qualified fixture
streams and prefixes. The Mech timing screen covered mozilla, nci,
webster, and x-ray, with identical streams from all three actors.
[Writer builder](build-mech-writer.py) · [Source, settings, and canonical artifacts](mech-writer-source.tar.gz)

## Size coverage

Keeping a second predecessor lets a three-byte lookup recover when a
different key occupied the most recent position in its bucket. Both
short-index variants produced smaller x-ray streams than libdeflate.
The two shared-index variants derive a candidate from the latest
position of a later four-byte anchor. Every Silesia stream passed
independent inflation and destination-prefix verification.

| Candidate | Compressed bytes | Extra bytes vs. libdeflate | Files at or below libdeflate size |
| --- | ---: | ---: | ---: |
| Shallow parser with match rewriting | 67,986,634 | +476,650 | 0/12 |
| Wider three-byte dictionary | 67,966,302 | +456,318 | 1/12 |
| Second three-byte predecessor | 67,959,054 | +449,070 | 1/12 |
| Shared four-byte index with four visits | 68,027,110 | +517,126 | 0/12 |
| Shared four-byte index with one visit | 69,151,457 | +1,641,473 | 0/12 |

[Lookup builders](build-coverage.py) · [Size verification](verify-coverage.py)

## Paired timings

Each screen used a warmup and all six actor orders in both traversals.
The totals average two sums of per-file medians. The second
three-byte predecessor row compares against the shallow parser with
match rewriting on all 12 Silesia files. The diagnostic keeps files
with larger output in the timing comparison.

| Candidate | Files | Candidate time | Paired worker | libdeflate | Candidate / libdeflate |
| --- | ---: | ---: | ---: | ---: | ---: |
| One checkpoint per group of four | 5 | 0.949437 s | 0.717631 s | 0.839944 s | 1.1304× |
| Rebase saved positions on refill | 5 | 0.748136 s | 0.716064 s | 0.837533 s | 0.8933× |
| Checkpoints and rebase on refill | 5 | 0.978386 s | 0.716920 s | 0.838221 s | 1.1672× |
| Mech combined code lookup for lengths through 16 | 4 | 1.732856 s | 1.709072 s | 1.111838 s | 1.5585× |
| Mech combined code lookup for all lengths | 4 | 1.776484 s | 1.713142 s | 1.119353 s | 1.5871× |
| Second three-byte predecessor | 12 | 2.110143 s | 2.040328 s | 1.876918 s | 1.1243× |

[Timings, sizes, and identities](summary.json) · [All timing blocks and stream checks](observations.json.gz) ·
[Qualified Mech results](../../window-suffix-monotone/README.md)
