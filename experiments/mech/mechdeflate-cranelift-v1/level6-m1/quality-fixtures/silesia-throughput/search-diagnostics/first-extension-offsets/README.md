# Level 6 fixed first-extension offsets

Each initial extension already had just one incoming width, either four
or eight bytes. The fixed-offset trial uses that width directly in the first
two word loads and advances by a constant when the words match. The other
trial also specializes the first mismatching word’s length calculation.

Both builds preserved all 81 fixture streams and 12 Silesia streams after
independent inflation. Both emitted search witnesses passed 499 admissions
and 221 fallbacks at each search site.

The screen covered dickens, reymont, webster, and xml in all six actor
orders per traversal. The pooled medians were slower for both candidates.

| Variant | Mech | Paired Mech | libdeflate | Mech / paired Mech |
| --- | ---: | ---: | ---: | ---: |
| Fixed first-word offsets | 0.674869 s | 0.672982 s | 0.666776 s | 1.0028× |
| Fixed offsets and mismatch return | 0.682182 s | 0.673765 s | 0.668609 s | 1.0125× |

[Checks and timings](summary.json) · [Raw actor orders](observations.json.gz) ·
[Build inputs](native-inputs.tar.gz) · [Replay](replay.py)
