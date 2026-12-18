# Level 6 regression check on Apple M1, 18 December 2026

The [previous comparison](../extent/) found a loss on the 8 KiB natural-text prefix with fresh compressor contexts. The earlier two passes both crossed from a faster Mech median to a slower one against C. This follow-up retained those results. It also directly retested both compilers and two alternative changes to packed reads.

**Decision.** Keep the [scan extent fix](https://github.com/mech-lang/mech/commit/b61861e727b2259af8b73b4e7a6768d4d319e1ff) for the formal run. Neither additional change demonstrated a repeatable improvement on the fresh-context target. Neither was included in the selected compiler. The formal results come from a separate run. These experiments use exposed data and development links.

## What moved

Each row below uses 16 four-visit blocks with two visits per build. Half the blocks began with each build. Case order reversed in the second half and the timing harness rotated the order of the four roles in each visit. Both context policies include output allocation and release. Fresh also includes context creation and destruction. The direct comparison uses the median of the 16 ratios of within-block medians. Intervals are descriptive 95% percentile estimates from 5,000 resamples of whole four-visit blocks. Time order and the choice of a case after an earlier loss limit inference. No control ratio was subtracted.

| Fresh contexts on prefix-natural-8192 | B / A | Interval | B / C | B faster than A |
| --- | ---: | ---: | ---: | ---: |
| [Scan extent fix / prior compiler](cold-history.csv) | 0.9953 | 0.9850–1.0108 | 0.9731 | 10/16 |
| [Same scan build on both sides](cold-identical.csv) | 0.9992 | 0.9923–1.0065 | 0.9780 | 9/16 |
| [Packed range calculation / scan fix](span-rotate.csv) | 1.0063 | 0.9961–1.0119 | 0.9981 | 6/16 |
| [Cold scalar fallback / scan fix](cold-rotate.csv) | 1.0014 | 0.9744–1.0168 | 0.9848 | 8/16 |
| [Cold scalar fallback / prior compiler](cold-combined.csv) | 0.9946 | 0.9824–1.0025 | 0.9832 | 10/16 |

The direct retest gave median visit-pair times of 56.16 and 56.19 µs for the original and scan builds. The ratio of these two summaries differs from the median paired ratio. C ran in both visits. Conditioning on which compressor ran first gave 1.0224 and 0.9949 for the compiler comparison. Under reuse the scan compiler measured 1.0106× C with an interval spanning parity. This retest leaves the original cause unresolved. The profile found no parallel history request here and two unchanged hot functions in the scan revision.

## Wider checks

* The [range experiment](span-change.patch) changed the bounds expression. Its actual Cranelift guard passed 2,394,808 comparisons with a wider-integer oracle. On the targeted input the two fresh Mech/C ratios were 0.9415 and 1.0287. See the [first pass](span-first.csv), [second pass](span-second.csv) and [identical-build controls](span-identical.csv).
* The [branch-layout experiment](cold-change.patch) marked the checked scalar fallback cold. Both fresh Mech/C ratios were favorable, but its direct ratios against the scan compiler were 0.9955 and 1.0034. The 273-case geometric means for both policies in both passes were slightly above one. See the [first pass](cold-first.csv) and [second pass](cold-second.csv).
* The tables include all 249 exposed Level 6 development cases outside the whole-file set plus 24 generated transfers. Each pass has 546 input and lifetime pairs. The 131,073-byte mixed input behind the last two formal misses remained below 0.69× C in these development comparisons. Neither experiment changed the Level 12 program object. Each passed the 30 selected Level 12 fixture checks, 18 clock-control pairs and six x-ray checks. Those are development comparisons only.
* The [artifact ledger](artifacts.csv) records the hashes of compiled components and test tools omitted from the review packet. The [line accounting](loc.csv) separates experiments and evidence tooling. The [record inventory](files.csv) contains every raw block, before and after stream receipts, link maps, code generation reports, plans, recipes, controls and check logs for these comparisons. SHA-256 values identify the inputs to each link. In the two broad passes A always denotes the scan compiler and B the experiment. The reference compiler for the direct retest is 83ac87b689.

## Replay

Use Python 3.14, the original brief, and the regenerated level 6 stage from the brief. Point INTEGRITY to the integrity-1217 directory in a clean benchmarks checkout at 358964e12fb154b75bcf5fa92ab273cdb0eeca4f. Run from this directory with a fresh destination. Use the manifest digest from a trusted copy of the evidence commit.

```sh
python3 -B replay.py "$PIN" "$INTEGRITY" "$BRIEF" "$STAGE" "$DEST"
```

Replay authenticates the raw inventory, verifies the recorded workers and component identities, regenerates the cases and validates the stream receipts. It checks the balanced visits, recomputes the tables and rescores the selected Level 12 cases. A replay checks retained records. A fresh timing needs the original development environment and new plans.
