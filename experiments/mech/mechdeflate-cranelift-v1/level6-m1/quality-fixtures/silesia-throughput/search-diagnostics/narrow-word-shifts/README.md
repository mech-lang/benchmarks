# Level 6 modulo-64 counts at one direct append

The most sampled direct-append site on webster used two explicit shift
count masks and an expression for 64 minus the filled bit count. The
trial reuses the modulo-64 behavior of Cranelift shifts and expresses the
right-shift count as the negation of the filled count. The other three
append sites keep their original Cranelift instructions.

The four site witnesses passed 2,400 cases and the linked build reproduced
all 93 streams and destination prefixes. Register allocation increased
the emitted parser from 117,856 to 118,152 bytes.

The four-file screen used all six actor orders in each traversal. The
candidate was within 0.27 ms of libdeflate on each traversal total.
Against paired Mech, it added 0.86 ms forward
and 1.14 ms reverse. Webster's paired time over libdeflate was 1.00356×
forward and 1.00143× reverse.

[Timing scores and build identities](summary.json) · [All timing blocks and stream checks](observations.json.gz) ·
[Cranelift sources and layout](native-inputs.tar.gz) · [Paired Mech build](../both-full-probes/README.md)
