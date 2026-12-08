# Level 6 history refill register policy and loop width

The current 81/81 worker's profiling run used the exact emitted encoder.
It collected 499 instruction samples on dickens and 1,563 on webster.
The refill accounted for 17.2% and 30.4% of those samples. Direct word
appends accounted for 6.4% and 42.2%.

The first candidate lets Cranelift prefer caller-saved registers in the
refill. The body shrinks from 364 to 332 bytes and preserves one general
register instead of ten. The second also fills eight positions per loop
trip. It loads the two input words before updating the history tables,
keeps updates in position order, and retains the original four-position
tail. Its body is 860 bytes.

Both kernel builds replayed byte for byte. Each passed the sequential
history witness in 40 cases covering 524,336 positions. Only the fixed
1,536-byte kernel slot changed in the linked code. Both variants reproduced
the 93 streams and destination prefixes.

## Four-file comparison

Each traversal timed dickens, reymont, webster, and xml in all six actor
orders. The paired Mech worker used the original refill with the same two
full-match probes and short-input reads.

| Candidate | Traversal | Mech | Paired Mech | libdeflate |
| --- | --- | ---: | ---: | ---: |
| Caller registers | Forward | 0.667430 s | 0.666018 s | 0.668145 s |
| Caller registers | Reverse | 0.677242 s | 0.675059 s | 0.679103 s |
| Two four-position groups | Forward | 0.670337 s | 0.666279 s | 0.666738 s |
| Two four-position groups | Reverse | 0.667967 s | 0.666252 s | 0.667950 s |

Both variants took longer than paired Mech in both traversal totals.
The time ratios on individual files and all actor-order blocks remain
available.

[Profile results](profile.json.gz) · [Profile inputs and observations](profile-samples.tar.gz) ·
[Timing scores and build identities](summary.json) · [All timing blocks and stream checks](observations.json.gz) ·
[Kernel sources and build recipe](native-inputs.tar.gz) · [Paired Mech build](../both-full-probes/README.md)
