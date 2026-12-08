# Register allocation weights for the Level 6 match search

The qualified Level 6 object reproduced byte for byte with explicit weights derived from the allocator's existing fallback loop-depth calculation. The fallback put 65,058 of 69,738 blocks at the maximum weight, including all 19 comparisons using the shared input-length bound. Multiplying those weights alone produced the same profile. The two timing variants changed weights only.

One variant clipped other block weights to one sixteenth of the maximum. The other counted natural loops proved by dominance and accounted for cyclic regions with at least one level of nesting. Each worker reproduced all 81 fixture streams and prefixes. The four-file screen covered mr, sao, webster, and x-ray. Both traversals used all six actor orders. All three workers emitted identical streams, and independent inflation recovered each input. The table averages the two sums of per-file medians.

| Candidate | Candidate time | Paired Mech | libdeflate | Change vs. paired Mech |
| --- | ---: | ---: | ---: | ---: |
| Relative weight for bounds checks | 1.060398 s | 1.062215 s | 0.697908 s | -0.17% |
| Depth from natural loops and cyclic regions | 1.091400 s | 1.078437 s | 0.705938 s | +1.20% |

The four-file screen measures the effect of the compiler settings. Full-suite timing qualification is recorded in the qualified results.

[Build settings and raw timing blocks](observations.json.gz) · [Lowered code and block layout](native-vcode.asm.gz) · [Profile generation](prepare-weights.py) · [Emission](emit-weights.py) · [Qualified run](../../window-suffix-monotone/README.md)
