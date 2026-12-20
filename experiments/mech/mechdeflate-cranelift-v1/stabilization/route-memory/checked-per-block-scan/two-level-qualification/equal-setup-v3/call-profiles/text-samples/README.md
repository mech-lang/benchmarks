# A run-counting loop and its table updates account for 11% of the 1 KiB text samples

On M1 the main thread spent 5,872 of 12,000 samples in the Level 6 checked entry on the natural 1 KiB prefix. The other name for the same bytes, Reymont, gave 5,779. Inside that entry the two ranges with a repeated width comparison, updates and back edges accounted for 1,369 and 1,356 samples. In the following item loop the byte stores and their tests accounted for only 120 and 132 samples. Replacing just these stores has little scope to close the 2.6 µs deficit. No sample on the periodic control or 4 and 8 KiB text cases landed in these particular ranges. Other copies of similar operations can occur elsewhere in the program.

| Level and input | Checked entry | Most sampled separate numeric phase | Samples in phase | System bzero |
|---|---:|---|---:|---:|
| 6 natural 1 KiB | 5,872 | 41845 vector | 2,294 | 5 |
| 6 Reymont 1 KiB | 5,779 | 41845 vector | 2,356 | 11 |
| 6 periodic 1 KiB | 7,590 | 12693 vector | 563 | 10 |
| 6 natural 4 KiB | 3,550 | 56724 vector | 4,203 | 1,174 |
| 6 natural 8 KiB | 2,652 | 56724 vector | 6,463 | 663 |
| 12 natural 1 KiB | 2,540 | 3161 no-growth composed | 4,169 | 810 |
| 12 Reymont 1 KiB | 2,657 | 3161 no-growth composed | 4,108 | 790 |

In the Level 6 vector phase beginning at address `0x10117b680`, the instructions at offsets `+0x7c`, `+0xb0` and `+0xcc` compare the current position in x11 against a word repeatedly loaded from stack offset 0x88. The first comparison branches on unsigned less than. On its fallthrough the next two test the reverse and original conditions. The next compiler experiment should check whether these comparisons have the same operands in SSA and whether the first selected edge dominates the others. Repeated machine addresses alone cannot prove that.

The [seven raw captures and symbol counts](m1/) include 84,000 samples. Both output checks passed in every capture. Reproduce the [interval counts](m1/intervals.csv) with `python3 -B attribute.py ORIGINAL_SAMPLER`. The [hash check](pin.json) ties these instruction addresses to the measured binary. The signal can interrupt after a stall and observes only the main thread. See the [plan](PLAN.md) and the separate [matched timing results](../../history-workers/comparison-17/findings.md).
