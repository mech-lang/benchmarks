# MechDeflate on Apple M1, December 18, 2026

**Release rejected.** The same Level 6 input missed the simultaneous upper bound in both orders. The Level 12 paired scores all passed. The executable identity, integrity, compiler and functional checks passed. The [actual verdict](verdict.json) is the authority for this archive. Two verifier invocations on the same data returned 2 with identical bytes. No new holdout has been drawn by the implementation team.

## What changed

The December 13 run remains rejected with 312,164 zero readings. The v2 fixture driver times whole batches, retains all calls and checks the timing protocol. There were 5,895,936 calls in positive-duration Level 12 fixture batches in the full run. This says nothing about the duration of any one call below clock resolution. The public and matched protocols have their own timing boundaries.

The codec, settings, profiles and limits stayed fixed relative to Mech 7ad9e1eaaf. The main gains came from scheduling independent history preparation by available work, allowing serial fallback, and publishing sparse history without a branch on every inactive entry. Limiting cleanup to occupied inline slots helped tiny calls. See the [controlled development studies](../development/README.md), including a forced parser that decoded correctly but changed 55 required streams and was discarded. The isolated prefetch trial did not improve 28,000-byte inputs. The existing pricing rules remain in place. The Level 12 result verifies the combined candidate. It does not establish a new Level 12 algorithmic improvement.

At exactly 1 MiB, five additional files beat libdeflate under both policies. These are mozilla, mr, ooffice, osdb and sao. The ratio of summed medians changed from 1.261 to 0.862 with reuse and from 1.260 to 0.860 fresh, going from 6 to 11 wins in 12 files under each policy. X-ray is the remaining loss. One byte higher, wins went from 9 to 10 for each policy. Across all 120 sizes and inputs under both policies the control had 117 lower medians and the candidate 154, with 38 gains and one loss. See the [per-input table](ledger.csv). The observations at overlapping lengths are retained as separate visits.

## Four separate decisions

| Question | Level 6 | Level 12 |
|---|---|---|
| Original public replication, warmed fixtures | 81/81 in each direction | 81/81 in each direction |
| Original public replication, direct calls on fixtures | 63/81 | 72/81 |
| Original public replication, direct whole files | 12/12 | 12/12 |
| Formal release | 184/186 simultaneous upper bounds below 1 | 558/558 strictly favorable paired scores |
| Matched reused compressors, fixtures | 69/81 | 76/81 |
| Matched fresh compressors, fixtures | 78/81 | 81/81, 80 in both orders |
| Matched whole files | 12/12 in each lifetime | 12/12 in each lifetime |
| Independent unseen confirmation | Pending | Pending |

See [public results including misses](public.json), [Level 6 simultaneous limits](level6-bounds.csv), [Level 12 paired scores](level12-paired.csv), [individual legs](level12-legs.csv) and [the original problem cases](level12-previous.csv). These protocols use different timing boundaries, repeat counts, actor sets and context lifetimes. The direct count and the matched count cannot replace a failed formal comparison.

### Why the release failed

Level 6 retained 3,906 observations. It requires the third largest of 21 session ratios below one for every input in each direction. For the already exposed fixture named `heldout-mixed-131073` the median was 0.930016 forward and 0.928260 reverse, but only 18 and 16 sessions won. The upper bounds were 1.075927 and 1.073866. Among 84 Mech blocks, 40 took 759–806 µs and 44 took 1,030–1,082 µs. The C range was 967–1,020 µs. [Raw spread summary](level6-spread.csv). The two clusters alone do not identify the cause. Under the separate matched protocol the reused Mech median for this input increased from 644.292 to 763.250 µs, still below the paired C median of 967.792 µs.

Level 12 passed all 30 crossed scores on the original five fixtures and all six for x-ray. Of 1,116 individual candidate legs, 1,115 favored Mech. In session 1 reverse, leg B on 16384-distribution-change lost by 0.080032%. Its paired score was favorable. The [miss file](all-actor-leg-misses.csv) also preserves four losses by the historical control F.

The mutation suite rejected 41 deliberate corruptions. The suite itself exited 1 because it also requires acceptance of the unmodified result. Treat that exit as a failed gate. A performance failure cannot be repaired by changing the verdict or rerunning unchanged measurements.

### Which matched problems remain

For each case and context policy, the value is median Mech time divided by median libdeflate time. A is the retained kraftfloor2mapped control and B is the frozen candidate. Visits follow A–B–B–A in independent processes. The second half reverses traversal. The reports keep Mech-first, C-first, early/late visit and C/C comparisons. Intervals use 1,000 resamples of matched blocks within visit and order. They are descriptive and have no adjustment for selection or shared machine effects. A pooled ratio below one can still be uncertain.

The total count of favorable fixture medians did not change against the concurrent control in any of the four cells. The exact slower fixture rows follow.

* Level 6 reused lost on empty, one-stored, seven-stored-prefix, eight-literals, eight-literals-prefix, eight-overlap, 128-biased-dynamic, prefix-periodic-1024, prefix-natural-1024, reymont-prefix-1024, prefix-natural-4096 and prefix-natural-8192.
* Level 6 fresh lost on prefix-natural-1024, reymont-prefix-1024 and prefix-natural-8192. The 8,192-byte case changes direction with order under both policies. Its reused median had favored Mech in the earlier audit.
* Level 12 reused lost on empty, one-stored, seven-stored-prefix, prefix-natural-1024 and reymont-prefix-1024. Fresh lost with C first on 16384-distribution-change at 1.028× despite the pooled 0.974×.

Across the entire 619-case inventory and two policies, B had 877 lower medians, A had 822. There were 57 gains and two lost wins, nci at 131,073 bytes fresh and 3-shift-5 reused. There were 361 slower rows against C, 344 slower against A, 57 intervals including parity, 41 order splits and 16 visit splits. Counts overlap. These 1,238 rows include repeated inputs and are not independent trials. The [637 flagged rows](exceptions.csv) include all exceptions and regressions. See [all groups](groups.csv), [the earlier audit crosswalk](historical-crosswalk.csv) and [cold timings and peak RSS](cold.csv). The ledger has 4,952 separate cold observations with per-process peak RSS. Process memory includes overhead outside the compression algorithm.

The controlled mixed data remain a clear limitation. Reused wins were 58/64 at 14,000 bytes and 3/64 at 28,000. Fresh wins were 61/64 and 2/64 respectively. Across 16 conditions only six upper endpoints favored B, four conditions crossed parity and six favored C. The endpoints in [contrast.csv](contrast.csv) are the second and fifteenth order statistics from the 16 known seeds. Both policies kept all 12 random cases. These are exposed development results. See the [reviewer instructions](../reviewer/README.md) for a new independent confirmation. A changed candidate requires a new freeze and new draws.

## Correctness, resources and code size

The full build retained 231 distinct compiler tests, predicate and pricing checks on the exact build, both negative builds and per-level coherent input mutations. The functional cases cover 252 production invocations and additional concurrent streams. The v2 pilot and negative protocol examples preceded the smoke and full runs. The stored and fixed-price proof checks ran on the frozen sources. Each pre- and post-run known check covers 619 entries for both implementations in both workers, including 186 published level/input pairs. Each actor must match its own stream. Seven Level 6 pairs have different legal streams. A further 415 inputs per level were checked with generated stream evidence on each Mech build on both sides of the timing pass. The exact prefix, completeness, lack of trailing bytes, capacity and inflated body matter.

The Level 12 work boundary on the 200,003-byte check was 1,560,493,922,482,040, within the unchanged 1,560,493,937,669,909 limit. The test also checks the immediately smaller allowance, preservation of the previous result on failure and successful retry. Recorded native stack budgets were 57,440 bytes for Level 6 and 11,856 for Level 12. The [line accounting](lines.csv) compares changed sources with Mech 7ad9e1eaaf and benchmarks 60bd6b345. Net changes in nonblank / noncomment lines were 0 / 0 for the codec, shared libraries, generated binding and configuration, +1 / +1 for the compiler, +58 / +39 for the runtime, +598 / +594 for tests and +2,109 / +2,083 for the benchmark harness. The development and evidence packaging programs are separate from this frozen build.

## Identity and scope

* Machine was one Apple M1 Mac mini, 8 GB, macOS 27.2.1 build 26B131, arm64. The toolchain used Python 3.14.6 and Rust nightly 2026-03-03, one offline Cargo build job. See receipts-03/prepare for the full identity.
* Mech revision `83ac87b6895ab442aeb1634529c5d3f3d9a7a328`. Benchmarks revision `358964e12fb154b75bcf5fa92ab273cdb0eeca4f`. The [freeze](freeze.json) SHA-256 is `07b67bcd5671bb79315e7ed66f2a864810467156c552f14c8e12fa3c68c8aa72`.
* The relocated archive SHA-256 is `cca8296c01ea41697b2b5eedd5ce626e1ccd96df1c1a06b2b7bb22445ae0c247`. The verdict SHA-256 is `859e948d76eb8032082a6d72d8cb0db10425eff435aeeca58cd47b00f126d4cb`. See [pins.json](pins.json) for the package tarball, CLI, source trees, plan hashes, brief input hashes, phase exits and evidence pins.
* This is a shared workstation. There was one timed job at a time. System processes remained active. A brief progress read overlapped part of the last matched visit. A high-CPU system compiler service was observed after matched collection and before public timing. Its earlier activity is unknown. Snapshots are retained. No observation was subtracted or retried.
* The two [pre-timing refusals](../restart/README.md) and the separate [development packet](../development/README.md) remain identifiable. The release result cannot be changed by subsequent development relinks.

## Replay without retiming

Use the checksum of SHA256SUMS from an independently trusted copy of this evidence commit. Run from this folder with Python 3.14. Set BENCH to the separate clean benchmarks checkout at the frozen revision. BRIEF is the supplied implementation brief directory containing the pinned inputs and history. LEVEL6 is the reference stage regenerated with the original Silesia corpus or preserved on the M1. OUT must be a new absolute directory.

~~~sh
X="$BENCH/experiments/mech/mechdeflate-cranelift-v1"
Q="$X/stabilization/route-memory/checked-per-block-scan/two-level-qualification"
# For a new stage only
python3 -B "$X/level6-m1/final-parallel/replay.py" "$CORPUS" "$LEVEL6"
python3 -B replay.py "$EXPECTED" "$Q/integrity-1217" "$BRIEF" "$LEVEL6" "$OUT"
~~~

The reader verifies the external pin and the [25,916-file inventory](files.csv), extracts raw evidence, and checks timing receipts, pre/post stream records and recomputed tables. Link maps are verified in memory by default. Use `--maps` to extract them too. Source trees, worker executables, package and corpus stay on the review machine. On that machine only, `--host "$WORK"` also runs the release verifier in the retained layout, regenerating its verdict. A successful replay of this experiment reports **rejected, exit 2**. Reading evidence does not prove which bytes were physically executed in the past.

For a clean rebuild use the frozen [plan](../../finish/PLAN.md) and [campaign](../../finish/campaign) with the supplied QUALIFY.md prerequisites. The archived audit/config-qual and audit/run-frozen give the original environment and recording commands. Use separate clean worktrees, a new empty work directory and new directories for phase logs. The required reference stages, compiler and actor builds must be present. Issue `bash "$Q/integrity-1217/finish/campaign" PHASE` once per phase. The initial phases are prepare, build, compiler-checks, functional, pilot and smoke. Next freeze the worker identities, run known-plan and public-plan and independently retain each printed pin before continuing. Keep the known-before, known-collect, known-after and known-replay series separate from performance, tamper and verify, and from public-collect and public-verify. Preserve all exits and use a new evidence pin for the generated public records. A new build is a distinct experiment.

