# Level 6 search, history refill, and register allocation trials

All seven workers independently inflated the 81 fixture streams and 12
Silesia streams, with exact destination prefixes. The seven smaller
fixture streams were preserved. The 12 Silesia files matched libdeflate
byte for byte at 67,509,984 bytes.

The search trials joined the two miss checks or compared the measured
length on a partial match. Their emitted parser grew by 600 and 576
bytes respectively as register allocation changed. The refill trials
computed the same three- and four-byte hashes with AArch64 vectors.
One also packed the gap writes. Each native refill passed 524,336
ordered updates across 40 cases and changed only its existing slot.

The late-code trials preserve the native register allocation and every
linked address. They remove explicit count masks before left shifts,
reuse the flags set by subtraction, or include that change together
with the immediate compare and Boolean simplifications.

The screen times four Silesia inputs in both traversals using all six
actor orders. Positive time changes are slower than paired Mech on
the sum of the per-file medians.

| Change | Forward delta | Reverse delta |
| --- | ---: | ---: |
| Combine miss checks | +19.50 ms | +19.67 ms |
| Compare partial match lengths | +5.77 ms | +6.33 ms |
| Vector hash calculations | +12.50 ms | +12.11 ms |
| Vector hashes and packed gap writes | +22.03 ms | +21.48 ms |
| Fold emitted left-shift masks | +0.50 ms | +0.38 ms |
| Reuse subtraction flags | −0.40 ms | −0.29 ms |
| Reuse flags and simplify Boolean checks | −0.41 ms | −0.93 ms |

The last candidate passed the complete paired comparison and the 81/81
fixture gate. Its pooled time of 2.055586 s is the new qualified result.

[Timing scores and identities](summary.json) · [Every timing block and stream check](observations.json.gz) ·
[Saved transforms, compiler inputs, and witnesses](native-inputs.tar.gz) ·
[Full qualification](../late-search-flags/README.md) · [Paired control](../both-full-probes/README.md)
