# Level 12 fixture parity investigation

Apple M1, December 17, 2026. These are development measurements. The December 13 release verdict remains rejected. Neither the historical results nor the 558-comparison admission protocol have been rewritten.

The five failed fixture cases each contribute six comparisons, one per session and traversal. Each comparison combines the original two crossed worker configurations. A pass requires a strictly negative paired change against libdeflate. One archive has to pass all 30. An individual worker leg can lose even if the combined score passes. The three clock controls and the separate x-ray file contribute zero to that denominator.

| Archive | Five fixtures | Individual fixture legs lost / 60 | Clock controls | x-ray |
|---|---:|---:|---:|---:|
| Direct reservation, baseline | 24/30 | 12 | 18/18 | 6/6 |
| Stored bound, kraft7 | 29/30 | 2 | 18/18 | 5/6 |
| Stored bound with wide keys, kraftwide | 27/30 | 6 | 18/18 | 6/6 |
| Stored and sampled fixed-price bounds, kraftfloor2mapped | 30/30 | 0 | 18/18 | 6/6 |

[Counts by condition](counts.csv) · [Compiler, archive, object and worker hashes](artifacts.csv) · [Every score](scores.csv) · [Failed comparisons and split decisions](exceptions.csv) · [Matched context results](matched.csv) · [Line accounting](lines.csv) · [Raw records](observations.tar.gz) · [Protocol pins](inventory.json)

Counts use measured ratios. A tie means exactly one, not a test of statistical equivalence. Missing refers to the stated development panel only. No confidence interval is implied.

The direct-reservation control is Mech c3b4977b12. The new stored-block proof is ce7378def5. It applies only when the encoder can bound every competing representation from the available matches and the byte frequencies. It retains the ordinary writer, header selection and checked entry path. In kraft7, the one mixed-input miss was +0.430248% in session 1 forward. The x-ray miss was +0.1003% in session 2 reverse. Wide histogram keys moved the file score but lost three fixture comparisons. Never combine these outcomes across builds.

The initial single-level kraftwide experiment used the exploratory branch-folding compiler. Rebuilding the two-level package with the direct compiler produced the very same Level 12 object. The digest table distinguishes both compilers. The branch-folding experiment was not adopted.

## One candidate across all five fixtures

The sampled-price build used the compiler proof in Mech 36afd1128533e01cf9ba2f7289c98d5acc75f001 and the library source and configuration recorded in 7ad9e1eaaf1b09ed0941826b81cd61af87dcf680. The combined library SHA-256 is `e7d2b38ab863f40cba50a652f6eb6249df5fe217db6bcbc38aaf9643f3d185f4`. Each cell below is an observed Mech/libdeflate time ratio. The score, computed from unrounded values, is a point comparison. These are development cases that guided optimization. The narrow margins do not establish a statistically significant lead or a result on unseen workloads.

| Fixture | Session 1 forward | Reverse | Session 2 forward | Reverse | Session 3 forward | Reverse |
|---|---:|---:|---:|---:|---:|---:|
| prefix-random-4096 | 0.713629 | 0.679132 | 0.678278 | 0.711222 | 0.652306 | 0.667746 |
| prefix-random-8192 | 0.602458 | 0.624896 | 0.606406 | 0.631487 | 0.614216 | 0.651843 |
| prefix-random-16384 | 0.971230 | 0.967107 | 0.967803 | 0.964212 | 0.973018 | 0.966831 |
| prefix-random-33027 | 0.981556 | 0.968119 | 0.977301 | 0.975628 | 0.981265 | 0.973139 |
| 16384-distribution-change | 0.982354 | 0.988749 | 0.975416 | 0.990313 | 0.980964 | 0.991293 |

The same archive passed x-ray with six ratios between 0.983238 and 0.990147 and no missed legs. Together these are 36 targeted comparisons on the six problem inputs. The other 87 cases in the 93-input release panel include the three clock controls. A diagnostic subset cannot stand in for 558/558.

The final archive and the reference C objects also passed a fresh untimed output test on all 81 fixtures and 12 full files at both levels. All 186 pairs matched their published lengths and SHA-256 values exactly. Independent zlib inflation checked every input, prefix, stream end and exhaustion of compressed bytes. The two linker warnings for platform metadata in program.o and level6.o are retained in streams.log. The linker assumed macOS.

The separate timing controls recorded 3,456 positive batch measurements for the affected workers on the three tiny cases, minimum 194 ticks. All four API suites passed and the generated probes returned zero differences across 415 inputs at each level. The public consumer needed 1,560,493,922,482,040 work units and 8,860,612 backing bytes at Level 12. Its work allowance was unchanged. The former direct-reservation object at Level 6 is unchanged.

The compiler accepts a disjunction of two conjunctions with the same guard when deferral of a code build is identical to the complete first conjunction. Removing the shared eligibility constraint or disconnecting deferral from the pricing pass caused both negative builds to be rejected. The unmodified solver compiled to identical bytes. The focused Rust test binary reports 129 checked-entry tests and 12 append tests. This used the native program and JIT feature set with the release dependency files. It is a focused development run, separate from a clean Cargo test of the release package.

## Experiments and controls

The fixture and file scores use the standing worker policies. In particular the compared worker lifetimes differ. Read these as measurements of these invocations. For an independent view, the matched panel times both arms reused and both arms fresh, including output release. Each panel has 11 inputs, the five fixtures and six additional randomly generated changes of distribution with prefix bytes. The rotation and draw are preserved for each panel. Compare builds within one panel because the new inputs differ across panels. Those draws are development evidence. Some have losses in both lifetimes. A new sealed evaluation is still required.

* comparisons1 compares the earlier reservation, stored proof, and wide-key builds in 198 visits. The single-level control is kraft4. It matches the previous Level 12 object. The improvement is concentrated on the two smaller random inputs.
* comparisons2 aborted before timing. The four-at-a-time append experiment failed the existing production work allowance. Its refusal and the failed builds are retained.
* comparisons3 and comparisons4 have 352 visits each. They isolate earlier phase hints, grouped append width and the restoration of register and layout hints. After removing the early eight-entry histogram optimization the four-wide variant fit the budget. Even with both hints restored it took 1.018× and 1.007× the pair version on the mixed fixture, reused and fresh. Grouped appends stay off. The independent compiler correction in 77d2cf5b87 fixes a cycle in the four-wide fallback and has differential tests. Diagnostic builds supplied phase information only.

* comparisons5 has 88 visits. The sampled-price build ran at 0.9789× the stored-bound control with both contexts reused and 0.9932× with both fresh on the mixed case. On the largest random fixture it regressed to 1.0060× and 1.0029× that control. These are build-to-build ratios.
* comparisons6 repeats the comparison alongside a stripped configuration and a full scan of cached match lengths. The sampled version ran at 0.9964× and 0.9969× the control on the mixed case. The scan was slower with the stripped settings. Restoring all phase options pushed the scan over the work limit by 273,269,599 units. Disabling the early histogram transformation broke the register profile. Disabling the fixed transforms alone still exceeded the work ceiling. No result from those rejected configurations was used. The final build uses the sampled bound and carries existing phase settings forward to their new identifiers.

The candidate was ahead on 5/5 target fixtures for both policies in comparisons5 and comparisons6, with no order splits. The additional draws give a different picture. For comparisons5 it lost on shift-0, shift-1, shift-2, shift-3 and shift-5 in both policies. For comparisons6 it lost on shift-2 and shift-4 in both policies and shift-5 with reuse. In total it lost 15 of 24 new case and lifetime comparisons, with three order splits across the 24. See matched.csv for the exact ratios, including every outcome on the alternative builds. These two panels do not establish general parity.

The matched panel comparisons describe the net change with the option enabled, including code layout. The mixed fixture had 29.6% of its prior profile samples in the backward path routine and 29.8% after. Sampling alone does not show how often this input skipped a fixed pass. There is no claim that the entire observed change is caused by that branch.

## Change accounting

Compared with c3b4977b12, the Mech library went from 2,364 to 2,386 nonblank noncomment lines (+22), or 2,509 to 2,540 nonblank lines including comments. Build policy has the same line count and the moved profile adds one serialized line. Compiler files gained 15 nonblank lines including the inline test and the independent, inactive append fix. The generated host stayed at 341 nonblank lines. Runtime implementation delta is zero. The line ledger separates source, shared compiler, test files, replay and development tooling. These counts describe this iteration only.

## Replay

Run from this folder in the benchmarks checkout using Python 3.12 or newer.

```sh
bash replay.sh
```

The replay includes 18 negative controls for identity, input, output, schedule and timing integrity. The replay checks the measurement archive and the pinned experiment inventories. It replays batch and file ticks, checks crossed schedules, worker bindings and stream hash comparisons, redraws generated inputs, exercises negative controls and regenerates the score, count and identity tables. The raw files include historical absolute paths as provenance. No worker is executed by this replay. The archive excludes toolchains, input corpora and binaries. The checks establish arithmetic and recorded identity consistency. They cannot independently prove which process executed historically.

To run the arithmetic checks from the Mech checkout at the revision above, use the following commands.

```sh
python3 -B libraries/mechdeflate/tests/check_stored_bound.py
python3 -B libraries/mechdeflate/tests/check_fixed_bound.py
```

For a fresh development run use the linked release-closeout tools, the original qualification workspace, inputs and toolchain. The archived equality scripts show the build, limits, validation, matched trials and file collection, including the offline Cargo host cache wrapper. Each arm requires a fresh output directory. The source, build configuration, object and library hashes are in the corresponding arm directory. The combined build checks the selected Level 12 object byte-for-byte and requires the previous Level 6 object unchanged. The public API exercises include a fixed ceiling of 1,560,493,937,669,909 work units. Do not relax this ceiling to time a rejected build.

This investigation uses an isolated copy of the development dependency cache. The clean-build failure and the remaining full qualification, Level 6, matched-lifetime and holdout requirements remain open. See [the earlier checkpoint](../next/README.md) for the prior results and reproducibility limits.
