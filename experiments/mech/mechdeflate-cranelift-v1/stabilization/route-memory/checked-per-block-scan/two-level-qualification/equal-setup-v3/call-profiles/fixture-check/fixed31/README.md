# Fixed vector bounds cut the 1 KiB text gap on M1

**Keep the compiler proof opt-in. Leave the production configuration unchanged.** The combined trial won **71/81 and 72/81** at Level 6 with reused setup in published and reverse order. In each order, **71/81** passed both the v3 median test and the paired audit. Level 12 reuse scored **76/81 and 75/81**. Both fresh levels scored **81/81** in each order. [All four builds](results.md) include the tuned and default controls, slower cases, CPU and thread counts.

This trial covers the 81 fixtures per level and alternating controls. It does not remeasure Silesia. The last full run of the [retained build 28](../../../history-workers/comparison-28/findings.md) scored 358/372 on M1, including 12/12 Silesia at each level under each policy. Its reused scores were 72/81 and 76/81. Remeasuring that same build here gave 71/81 and 76/81 in both orders. The separate [runtime trial 30](../../../history-workers/comparison-30/findings.md) scored 357/372 and was excluded from these builds. The M3 and independent blind tests remain open.

## How much remains

For the two 1 KiB Level 6 text records and both orders, reuse fell from 12.12–13.19 µs on tuned 28 to 11.82–11.93 µs with fixed views and 11.41–11.56 µs with both changes. The combined trial cut Mech time by 4.6–13.5% in matched comparisons. Its libdeflate peer took 9.49–9.68 µs. The remaining gap was 1.74–1.92 µs. Mech lost all 48 paired rounds with reused setup and won all 48 with fresh setup. The records have the same input bytes and count as two fixtures, so they give repeated observations on one input.

Reused 4 KiB and 8 KiB text flipped to wins only in reverse order with both changes. At 4 KiB Mech won nine rounds. At 8 KiB it won six and the median paired difference was **785 ns slower**. The 32 KiB held-out window flipped to a loss even though the median paired difference favored Mech by 84 ns. Level 12 also changed verdicts with identical linked code. Run order and variation in the C peer matter. Neither compiler experiment justifies changing the tuned build.

[All 2,624 records](results/cases.csv) include round counts, median ratios, process CPU, threads and both verdicts. [All 1,968 changes](results/changes.csv) include both candidates against tuned 28 and the combined build against the proof alone. Times are in ns. Positive changes mean slower. The table below lists every v3 verdict change from tuned 28.

| Build | Order | Level | Case | Setup | Result | Δ Mech µs | Δ C µs |
|---|---|---:|---|---|---|---:|---:|
| Fixed | published | 12 | prefix-natural-1024 | reuse | Gained | -3.917 | -3.737 |
| Combined | reverse | 6 | prefix-natural-8192 | reuse | Gained | -3.035 | +1.792 |
| Combined | reverse | 6 | prefix-natural-4096 | reuse | Gained | -0.060 | +0.527 |
| Combined | reverse | 12 | prefix-natural-1024 | reuse | Lost | +0.300 | +0.018 |
| Combined | reverse | 6 | heldout-window-32768 | reuse | Lost | +14.896 | +3.500 |
| Fixed | reverse | 12 | prefix-natural-1024 | reuse | Lost | +3.689 | -0.315 |
| Fixed | reverse | 12 | prefix-natural-1024 | fresh | Lost | +3.518 | -0.286 |
| Fixed | reverse | 12 | reymont-prefix-1024 | reuse | Lost | +2.929 | +0.200 |
| Fixed | reverse | 12 | 320-overlap | reuse | Gained | +1.808 | +7.352 |
| Fixed | reverse | 12 | eight-overlap | reuse | Gained | -2.549 | +3.292 |

## What the compiler proved

[The compiler change](https://github.com/mech-lang/mech/commit/5b4f0adeab2fb21efc732fdc3358d3a4d708bc37) is integrated with [source-derived history](https://github.com/mech-lang/mech/commit/0dcba629630551a7a63a104ece57eb891c66a26a). The [code](../check31/change.patch) and [tests](test.patch) match the integration diff byte for byte. The compiler patch added 125 lines and removed 14. Tests added 34 and removed 19. Runtime, Mech source and production settings had zero changes.

The [opt-in setting](../check31/config.patch) makes a fixed matrix shape a ceiling on the length worth guarding. The compiler derives the needed minimum from a bounded index and the exact immutable length loaded from the call packet. Before dispatch the caller tests the initialized length, even when a dimension is already known to be one. A shorter view executes the general body. Unknown ranges retain their checks. Growing views, shared bodies and worker callbacks outside the local dispatch are excluded. There are no new name, fixture, element-width or compressor-constant tests. Existing configuration selectors and the older path without a local fallback remain separate work.

The [emission audit](audit.log) found five vector bodies. In two functions with the same 8,512-element declared extent, different index expressions required 8,448 and 8,192 elements. The other three floors were 65,536, 8,448 and 8,448. The proof removed 33 conditional branches across these vector bodies. It also added a general body of 803 instructions and 94 conditional branches, and the outer entry gained 131 static stack operations. The counts describe the generated code. Execution frequency varies by input.

| Sampled vector loop | Instructions | Comparisons | Conditional branches | Stack operations |
|---|---:|---:|---:|---:|
| [Tuned 28](before.s) | 1,762 | 245 | 225 | 47 |
| [Fixed views](../check31/counts.csv) | 1,659 | 234 | 214 | 29 |
| [With comparison reuse](../check31-pair/counts.csv) | 1,593 | 222 | 202 | 27 |

The [combined configuration](../check31-pair/config.patch) also reuses dominating window facts and complementary predicates. In a different loop, vector 56724, this reduced branches from 248 to 239 and increased stack operations from 106 to 144. The [earlier source-only experiment](source/counts.csv) was inspected without timing.

## Verification and reproduction

The [freeze commit](https://github.com/mech-lang/benchmarks/commit/8053ed6106e3434c999adfb8d9f1de2ed2c6a928) preceded all timing. See the [plan and replay commands](PLAN.md), [raw records](raw/) and [machine input hashes](identity.log). Both candidates used the same runtime, public API, resource limits, Level 12 object and libdeflate peer. Only the linked Level 6 object differed. Rebuilding with the original default and tuned configurations matched the original objects, header and wrapper byte for byte. The [alternate 130-byte match and 16 KiB window](alternate-test.log) verified 15,995 matches, a longest distance of 16,379 and the expected transition from zero to one to two workers.

[Integration tests](test31-result.log) passed 429 focused tests with debug assertions and overflow checks. [Standalone compiler tests](leaf-tests.log) passed 416. Both [fixed](../check31/checks/) and [combined](../check31-pair/checks/) builds passed the C11 consumer, work and backing boundaries, 8,245 capacity pairs, 24,735 preserved denials, 1,024 overlapping calls on eight threads and 3,072 ownership trials per level. The link logs include the macOS linker warning about missing platform load commands in the generated objects.

Apple M1 ran macOS 27.2.1 with rustc 1.96.0-nightly (ec818fda3), Cranelift and Apple clang 17.0.0. Both compressors reused setup outside timing or both created and destroyed it inside timing. Each measurement rotated the four roles across 12 rounds. Tuned Mech used up to four threads at Level 6 and one at Level 12. Default and libdeflate used one. The [timed work totals](results/totals.csv) sum to 109.625 seconds of process CPU for Mech and 122.881 seconds for libdeflate, including all builds, orders and controls. Replaying the raw logs twice reproduced the published tables byte for byte.
