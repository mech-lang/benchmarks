# MechDeflate versus libdeflate on Apple M1

The final Level 6 run won 81/81 fixtures and all 12 Silesia files at simultaneous 95% confidence. [Final timings, streams, and exact worker replay](final-parallel/README.md)

The first Level 6 implementation and the frozen Level 12 build were timed on the
12 Silesia files as separate raw DEFLATE streams. The later Level 6 fixture and
holdout runs are recorded separately. [Fixture results](fixture-parity/README.md) · [12-win Silesia holdout](silesia-holdout-7/README.md) · [Previous selected holdout](silesia-holdout-4/README.md) · [History refill and sampling experiment](silesia-holdout-5/README.md) · [Match scan experiment](silesia-holdout-6/README.md) · [Previous Silesia holdout](silesia-holdout-3/README.md) · [Earlier Silesia holdout](silesia-holdout-2/README.md) · [First Silesia holdout](silesia-holdout/README.md)
The existing native host timed the encoder call on preloaded input. Each pair
received a warmup and one timed call in each order per file. The table sums
the per-file median times. zlib recovered all inputs from all four encoders.

| Level | Mech time | libdeflate time | Mech median wins | Mech bytes | libdeflate bytes |
| --- | ---: | ---: | ---: | ---: | ---: |
| 6 | 8.141 s | 1.925 s | 0/12 | 69,172,233 | 67,509,984 |
| 12 | 28.463 s | 33.678 s | 12/12 | 64,681,628 | 64,681,628 |

Mech L6 took 4.23× as long and produced 2.46% more bytes. Mech L12 used 15.49%
less time and produced identical compressed streams. Mech L12 won in both
timing orders on 11 files. `mozilla` changed winner with order, and `x-ray`
had a 0.18% median margin.

The L6 and L12 libdeflate actors use the same pinned encoder object. The L6
build changes the level argument in the existing deployment wrapper. The
recompiled L12 wrapper and linked machine code match the frozen reference.
Mech L6 uses the new hash-chain entry. The L12 Mech actor is the frozen
thin-host build used for the historical control.

On both `mozilla` and `x-ray`, the Mech L6 sampler reported hot offsets at
the match loop guard. The generated instructions form and combine the probe,
link, window, and match-length tests and reload the current position from the
stack. Mech uses a 512 KiB hash table and ring with 64-bit links on these inputs.
libdeflate uses a 256 KiB match finder with 16-bit links, a direct three-byte
table, and a four-byte chain. [Pinned libdeflate match finder](https://github.com/ebiggers/libdeflate/blob/92e6a0db9fa848d742f9eb286c92afc60f2c3dda/lib/hc_matchfinder.h)

[Raw timing orders, stream hashes, binary identities, and sampling counts](m1-libdeflate.json)
