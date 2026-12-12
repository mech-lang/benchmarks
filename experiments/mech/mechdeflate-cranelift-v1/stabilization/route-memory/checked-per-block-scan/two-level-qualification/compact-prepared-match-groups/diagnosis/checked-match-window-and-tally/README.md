# Checked match windows and literal tally on M1

The public C11 baseline is the [bookkeeping archive](../cost-cursors-and-bookkeeping/README.md). Each link uses pinned libdeflate and validates the frozen raw streams independently. The paired runner excludes its first correctness call and alternates actor and implementation order. X-ray has four timed calls. All measured cases and both wall and thread times are retained. [Runner](../outlined-reads-and-short-calls/compare.py) · [Artifact and measurement hashes](identities.json)

## Match reads

Replacing the two defaulting word loads at the Mech source level reached two different production admission failures. Level 6 declined the enclosing Tail at 99 → 98. Level 12 declined the packed-skip scan at 476 → 475. Both refused before object publication. [Source patch](match-window-source.patch.gz) · [First admission refusals](source-admission.json)

A separate compiler probe required a current bounds fact for every byte and a current overflow fact for every checked addition in the packed expression. It emitted the same object as the Level 6 geometry control and the same Level 12 object as the shipped archive. [Traversal probe](traversal-read-bounds.patch.gz)

The scalar read-limit probe replaced the unsigned length and offset tests with a strict comparison against the clamped readable limit. The shorter form retains the same range including an empty view, all existing geometry checks, and the checked scalar path. The first prototype used a vector-only saturating instruction. The measured version uses scalar maximum and subtraction. At Level 6 it kept Silesia at 12/12 and went from 74 to 73 fixture wins in the paired screen against the [geometry-only control](../checked-word-geometry/README.md). The summed Mech fixture medians were 29.564 ms in the control and 29.577 ms in the candidate. The Level 12 object matched the archive. [Patch](scalar-read-limit.patch.gz) · [Level 6 timings](scalar-read-limit-level6.json.gz)

## Level 12 literal tally

| Diagnostic | Archive fixture wins | Candidate fixture wins | Archive Mech / libdeflate on x-ray | Candidate Mech / libdeflate on x-ray |
| --- | ---: | ---: | ---: | ---: |
| Always use grouped tally | 76/81 | 74/81 | 350.662 / 345.139 ms | 353.833 / 345.168 ms |
| Batch two selected literals | 74/81 | 74/81 | 357.749 / 345.264 ms | 355.728 / 346.758 ms |

The two-literal candidate checks the next slot and preserves each increment's source order. A prefix route could bypass the original ordinal definition, so the admitted version derives the exact ordinal in the pair guard. The candidate lost all four timed x-ray calls to libdeflate. It was faster than the control in the first two calls, when that control took 364.344 and 365.408 ms. In the last two calls the archive took 350.766 and 351.154 ms and beat the candidate. [Initial lowering refusals](initial-lowering-refusals.txt) · [Grouped configuration](grouped-tally.mcfg) · [Grouped timings](grouped-tally-level12.json.gz) · [Pair patch](paired-tally.patch.gz) · [Pair timings](paired-tally-level12.json.gz)

## Natural-alignment allocator call

The runtime probe calls the pinned allocator's ordinary allocation function for sizes and alignments covered by its existing natural alignment predicate. It uses the same allocator and checked encoder objects and preserves both exact work/backing boundaries. The matched screen gained two Level 6 fixture wins and lost two Level 12 fixture wins. Level 6 Silesia remained 12/12 and Level 12 x-ray remained a loss. The allocator variant's Mech x-ray median was 351.047 ms against libdeflate at 344.608 ms. [Patch](natural-allocation.patch.gz) · [C11 consumer](natural-allocation-consumer.txt) · [Level 6 timings](natural-allocation-level6.json.gz) · [Level 12 timings](natural-allocation-level12.json.gz)

The initial allocator attempt reused the same Cargo artifact for both links. The identical runtime digest caught the cache hit. Those observations are kept as a same-runtime control. The allocator comparison above rebuilt the changed source and required distinct runtime hashes before timing. [Same-runtime Level 6 rows](same-runtime-control-level6.json.gz) · [Same-runtime Level 12 rows](same-runtime-control-level12.json.gz)

All code changes here are diagnostic. The public package and pinned benchmark inputs are available in the [base release recipe](../../README.md#rebuild). Build the diagnostic compiler with the named patches against the compiler revision and archived settings. The retry compiler uses `MECH_DIAGNOSTIC_TALLY_PAIR=1` for the pair and `MECH_DIAGNOSTIC_PACK_LIMIT=1` for the scalar read limit. Rebuild the allocator variant from the package's generated binding and use the unchanged two encoder objects when linking its public API.
