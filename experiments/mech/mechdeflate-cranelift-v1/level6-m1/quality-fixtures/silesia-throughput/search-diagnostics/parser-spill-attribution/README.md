# Register allocation in the qualified Level 6 parser

The native compiler emitted the same object with inspection enabled.
It captured the checked parser as Cranelift IR, 114,720 native bytes,
and 1,293 relocations. The standalone replay matched all native bytes
and relocation records with the pinned Apple AArch64 settings.
All 28,680 instruction positions agreed. Every qualified parser sample
mapped to the exact replay.

The two block profiles use sampled elapsed time and a blend of sampled
time with estimated visits traced through mandatory control-flow edges.
The larger weighted parsers have the same 116,096-byte slot as their
paired control. The linked instructions outside the parser come from the
original object. A separate screen compares the padded control with the
qualified executable.

A second register-allocation experiment stores private spills in the
low 64 bits of previously unused preserved vector registers. The
backend validated 655 calls. It rewrote 780 transfers with four
registers, 773 with four while keeping paired loads, and 1,455 with
eight while keeping paired loads. The eight-register build grew its slot
by 128 bytes. The allocator checker passed.

All timed workers reproduced all 81 fixture streams and destination
prefixes, including seven smaller than libdeflate. They matched all
12 pinned Silesia streams at 67,509,984 bytes after independent
inflation. Every screen timed dickens, mozilla, nci, webster, and x-ray
in all six actor orders per traversal.

| Build | Candidate | Paired Mech | libdeflate | Change vs paired Mech |
| --- | ---: | ---: | ---: | ---: |
| Standalone lowering with separate return authentication | 1.792950 s | 1.789630 s | 1.293101 s | +0.19% |
| Second optimization pass | 1.772291 s | 1.779432 s | 1.279674 s | −0.40% |
| Padded control | 1.987863 s | 1.984284 s | 1.414191 s | +0.18% |
| Sample time | 1.894514 s | 1.869473 s | 1.346792 s | +1.34% |
| Blended block weights | 1.954950 s | 1.917822 s | 1.407025 s | +1.94% |
| Four preserved registers | 1.874301 s | 1.864564 s | 1.344417 s | +0.52% |
| Four registers with paired loads | 1.792038 s | 1.787110 s | 1.276977 s | +0.28% |
| Eight registers with paired loads | 1.781705 s | 1.764438 s | 1.266293 s | +0.98% |

The second optimization pass used the same checked IR and the
standalone target with return authentication and return emitted
separately. It was faster in both screen orders. The block-profile
screens used their matched padded control. Libdeflate times varied
across screens, including direction totals from 1.249 to 1.484 seconds
for the replay and register trials.

[Timings and identities](summary.json) · [Every timing block and stream check](observations.json.gz)
· [Native replay inputs](replay-inputs.tar.gz) · [Original sample data](../outlined-parser-profile/README.md)

## Full comparison for the second optimization pass

Each build won 81/81 fixtures in each traversal. The candidate
reproduced all 81 qualified streams and all 12 libdeflate streams
after independent inflation. Silesia totals 67,509,984 compressed
bytes per build. The candidate won 0/12 Silesia timings in each order.

| Silesia traversal | Candidate | Paired Mech | libdeflate |
| --- | ---: | ---: | ---: |
| Forward | 2.805927 s | 2.817608 s | 2.031084 s |
| Reverse | 2.891113 s | 2.885267 s | 2.076334 s |
| Pooled | 2.848520 s | 2.851438 s | 2.053709 s |

The candidate saved 2.9 ms in the pooled paired comparison and took
1.3870× libdeflate's time. The forward improvement and reverse
regression differed in sign. The existing reference measured
2.598124 s with a 1.874717 s libdeflate control.

[Full results](full-repeat-optimizer.json) · [Raw timings and stream checks](full-repeat-optimizer-observations.json.gz)
· [Replay command](replay-repeat-optimizer.sh) · [Qualified benchmark](../scan-region-layout/README.md)

Replaying the unpacked inputs reproduced the native object and
linked executable byte for byte. [Replay hashes](repeat-optimizer-replay.json)
