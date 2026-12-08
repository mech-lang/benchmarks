# Grouped history updates for equal input bytes

Seven equal bytes give four identical keys for both history tables.
The grouped path reads and updates each head once. It writes the
original predecessor distance for the first position and distance
one for the remaining three. The model agreed on all 3,072 cases
at fill and epoch boundaries.

The census counted 1,990,059 eligible groups out of 52,984,619
across Silesia, or 3.76%. The eligible share was 27.16% on mr,
8.22% on samba and 6.35% on mozilla.

The build independently inflated all 81 fixture streams and all
12 Silesia streams, reproducing their output and destination
prefixes. Silesia totaled 67,509,984 bytes. The seven-file screen
used all six actor orders per traversal. The paired control used
the same compiler with the parser in the entry function.

| Traversal | Candidate | Paired Mech | libdeflate |
| --- | ---: | ---: | ---: |
| Forward | 2.280163 s | 2.288089 s | 1.606804 s |
| Reverse | 2.227717 s | 2.232951 s | 1.567845 s |
| Pooled | 2.253940 s | 2.260520 s | 1.587324 s |

The grouped build took 0.29% less time overall and 1.87% less time
on mr in this screen. It took 0.58% more time on nci and 0.21%
more on webster.

[Timing summary and hashes](summary.json) · [Raw timings and stream verification](observations.json.gz)
· [Input census](census.json) · [Group model](check-index.py) · [Mech build inputs](sources.tar.gz)

## Grouped updates in the separate parser

The final parser had 124,752 bytes of native code and a 3,488-byte
frame. All 81 fixture streams and destination prefixes matched
the qualified build. The worker won 81/81 fixtures in both orders,
with 74 identical streams and seven smaller streams against
libdeflate. All 12 Silesia streams matched libdeflate byte for byte
at 67,509,984 bytes.

The Silesia candidate took 2.614458 s against 2.597703 s for paired
Mech and 1.876146 s for libdeflate. It used 0.65% more time than
paired Mech and won 0/12 Silesia timings in each traversal.

The native object and worker reproduced byte for byte from the
unpacked source and settings package.

[Full results](full-outlined-summary.json) · [All timing blocks and stream checks](full-outlined-observations.json.gz)
· [Build inputs](outlined-inputs.tar.gz) · [Replay command](replay-package.sh) · [Replay hashes](replay-hashes.json)
