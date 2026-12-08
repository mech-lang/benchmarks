# Prefix identity inferred from the hash and suffix

The four-byte prefix hash is the upper half of a 32-bit product.
Two words differing only in their first byte have a circular product
distance of at least 4,293,155, while a shared hash bucket spans
65,536 product values. Thus an equal four-byte suffix at offset one
and membership in the same bucket establish an equal prefix. The
optimization starts after the first 32 KiB so every live predecessor
is beyond the special position-zero seed.

The shared guard infers the prefix when a suffix comparison succeeds
at offset one. The separate loop applies the same proof to the
initial probe with a full input window. Both preserved all 81 fixture
streams and destination prefixes, and matched libdeflate on all 12
Silesia files. Independent inflation recovered every input.

| Five-file build | Candidate | Paired Mech | libdeflate | Change vs Mech |
| --- | ---: | ---: | ---: | ---: |
| shared-guard | 1.793691 s | 1.789537 s | 1.249315 s | +0.23% |
| separate-loop | 1.803688 s | 1.787967 s | 1.249127 s | +0.88% |

The paired Mech worker used the same qualified source with its
unweighted compiler settings. Each traversal used all six actor
orders. Both variants took longer in both orders.

[Timing summary](summary.json) · [Raw observations](observations.json.gz) · [Build inputs](sources.tar.gz) · [Hash proof](check-proof.py)
