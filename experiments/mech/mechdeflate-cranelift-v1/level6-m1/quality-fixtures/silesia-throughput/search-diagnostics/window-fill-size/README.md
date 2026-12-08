# Changing the index fill size

The index normally prepares up to 16 KiB at a time. Three variants
use chunk boundaries at 4, 8, and 32 KiB. The 32 KiB version caps
each fill at 32,767 positions so a probe one position before the
fill can still read its short link. Long links keep the same
64 KiB ring. The head rebasing and search depth also stay the same.

The model checked 4,178,176 bounds for both rings. All variants
reproduced the 81 fixture streams and destination prefixes. Each
matched pinned libdeflate on all 12 Silesia files after independent
inflation.

| Five-file build | Candidate | Paired Mech | libdeflate | Change vs Mech |
| --- | ---: | ---: | ---: | ---: |
| fill-4k | 1.779635 s | 1.769980 s | 1.248687 s | +0.55% |
| fill-8k | 1.766300 s | 1.769396 s | 1.249383 s | -0.17% |
| fill-32k | 1.818698 s | 1.804632 s | 1.264087 s | +0.78% |

Each traversal used all six actor orders. Both Mech actors used
unweighted compiler settings.

[Timing summary](summary.json) · [Raw timings and stream checks](observations.json.gz) · [Build inputs](sources.tar.gz) · [Ring proof](check-ring.py)
