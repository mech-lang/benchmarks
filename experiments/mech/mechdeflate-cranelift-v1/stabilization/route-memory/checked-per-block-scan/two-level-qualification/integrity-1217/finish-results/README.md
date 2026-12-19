# MechDeflate on the M1 · December 18, 2026

**The [new formal qualification](qualification-04/README.md) passed.** On one M1, Mech b61861e727 passed 186/186 Level 6 comparisons and 558/558 Level 12 paired comparisons against libdeflate. The release verifier accepted the [same archive](qualification-04/verdict.json) on both runs and during [host replay](qualification-04-replay.txt). The previous rejection remains available below.

Three forward warmed fixtures and 20 matched fixture and lifetime combinations lost in separate tests. Both levels won on all 12 full files with fresh and reused contexts. Independent confirmation on unseen inputs is pending.

| Build and evidence | What was tested | What happened |
|---|---|---|
| [Mech b61861e727](https://github.com/mech-lang/mech/commit/b61861e727b2259af8b73b4e7a6768d4d319e1ff) · [Qualification 04](qualification-04/README.md) | Clean compiler, one two-level library, all three protocols | Both former Level 6 misses cleared. Level 12 retained 558/558. [One of 1,116 legs](qualification-04/level12-legs.csv) still favored C. |
| [Mech 83ac87b689](https://github.com/mech-lang/mech/commit/83ac87b6895ab442aeb1634529c5d3f3d9a7a328) · [M1 qualification](qualification/README.md) | One two-level archive, including the original public replication and the matched-lifetime study | Level 12 passed 558/558 paired comparisons. Level 6 passed 184/186. Two misses on the same input blocked release. |
| [Mech b61861e727](https://github.com/mech-lang/mech/commit/b61861e727b2259af8b73b4e7a6768d4d319e1ff) · [compiler experiment](extent/README.md) | Change the Level 6 compiler output alone and compare both context policies twice on 273 inputs | The problem input improved by 14.5–15.7%. All 96 new calls beat paired C. A generated case improved by about 12%. The repeated fresh 8 KiB reversal remains uncertain. |

The [development work](development/README.md) reduced cleanup work and changed how the runtime schedules and publishes match history. At exactly 1 MiB the number of lower medians against libdeflate increased from 6 to 11 of 12 in each lifetime. The later change in [prepared_matches.rs](https://github.com/mech-lang/mech/blob/b61861e727b2259af8b73b4e7a6768d4d319e1ff/hosts/gpu/src/native_artifact/program/compact/prepared_matches.rs#L91-L104) uses the endpoint of the actual scan to avoid starting work that cannot help. See [original code accounting](qualification/lines.csv) and [the additional compiler and test lines](extent/loc.csv).

## Review the evidence

1. Start with the [accepted formal verdict](qualification-04/verdict.json), [Level 6 bounds](qualification-04/level6-bounds.csv), [Level 12 pairs](qualification-04/level12-paired.csv) and [original public replication](qualification-04/public.json).
2. Check [all 1,238 matched rows](qualification-04/ledger.csv), [changes since the previous attempt](qualification-04/changes-from-03.csv) and the [8 KiB regression check](regression/README.md). The fresh 8 KiB comparison remains unresolved.
3. [Replay the published evidence](qualification-04/README.md#replay-without-retiming). The packet records the exact commands, digests, timing data and negative tests. Use the [current independent challenge](reviewer-04/README.md) only for this archive. Its identity was [published before timing](https://github.com/mech-lang/benchmarks/commit/efee2f578239a12320bba1af4427643fad77415c).

## Earlier attempts and controls

1. Start with the [recorded verdict](qualification/verdict.json), [all matched results](qualification/ledger.csv) and [exceptions](qualification/exceptions.csv). The original 312,164 zero readings remain a historical rejection. This run retained all 5,895,936 Level 12 fixture calls in timed batches. One of 1,116 individual Mech legs was slower even though all paired scores passed.
2. For failures and alternatives, see the [staging and compiler refusals](restart/README.md), [two discarded schedules](followup/README.md) and [the new experiment's exceptions](extent/review/exceptions.csv). In the latter, fresh `prefix-natural-8192` flipped from a lower to a higher median than C in each pass. All four intervals span parity. It also lost in the original matched qualification. The cause remains unresolved.
3. Recompute the [qualification](qualification/README.md#replay-without-retiming) and the [later experiment](extent/README.md#reproduce-the-results) separately. Use a clean checkout of [the measurement tools](https://github.com/mech-lang/benchmarks/tree/358964e12fb154b75bcf5fa92ab273cdb0eeca4f). The [experiment replay transcript](extent-replay.txt) records both 546-row passes. Each packet includes its own raw data, inventory and limitations.
4. The [reviewer instructions](reviewer/README.md) identify the first archive only. Independent confirmation has not been run. Qualification 04 has its own archive and protocol commitment. Its result leaves the previous rejection unchanged.

## Pins for replay

These SHA-256 digests cover the SHA256SUMS files. Verify this Git revision independently before using them.

~~~text
106c1d741e5046e010a9ac9e585c65d245e84cb914f0029681b8f40939e7fdb9  qualification-04/SHA256SUMS
06babd04fd5b9e1b22debc62232559a83f32093d0e5f252568844ac1476bfacd  reviewer-04/SHA256SUMS
7bfe382b1348f20013cf71c2ffe42d1c7f06b575adca66e20ab009a183bc3ea6  regression/SHA256SUMS
f18c7388cc44f52e825da1e2a2dd332facfad2ec669ac980246058a955eee816  development/SHA256SUMS
f4c59c145a21bf200472da0d34c0acf1c5e8c9c758e5d73b381ff6ddceec36aa  restart/SHA256SUMS
0b6fff5ff3836c7ff78679c08e8225eb5ce8618287fdf2a8338006d5a8ee21ac  reviewer/SHA256SUMS
fa662ca6a54194b9c79e8d38a4532fffbe6b611fc73cdf7e5a1973a60124835e  qualification/SHA256SUMS
0f95f32fc2c0a784443f5abc3b71487601721751b1695554ef6937ff52947f37  followup/SHA256SUMS
47d4d87862b0036b3fdc7a742de0eb8b18ded12faa7beac08387e527c4057fbd  extent/SHA256SUMS
~~~

