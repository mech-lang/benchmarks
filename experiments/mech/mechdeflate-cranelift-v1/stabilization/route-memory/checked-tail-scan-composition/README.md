# Checked Tail scan composition

The candidate compiler commit is `0be1b1121063bf40b82f0e67485a7d450fe9899b` (tree `5e066b637024c3e4ee1f9d61e2d8a797416fc95c`). [Review the compiler changes](https://github.com/mech-lang/mech/compare/978043b621d45523ae5434a80e73373b987bae32...0be1b1121063bf40b82f0e67485a7d450fe9899b).

This interim handoff records the limits snapshot test, 22 focused checked-entry tests, 23 focused invocation tests, and the two nearby scan refusals. Those checks reused the pinned optimized dependency graph. The standard Cargo test selections are still running. The release witness archive and offline C11 replay passed. The pinned release CLI build finished on Apple M1. The initial focused checks used the compiler at `196cb9da68a44af653d3f325c5986493c085ec6d`. The scalar-result follow-up adds a tuple projection refusal. Its focused regression passed with the updated proof.

The linked Rust countdown selection passed all five tests. The original 325-byte scan produced identical v8 objects from source and independently decoded bytecode. Both linked forms required 278,592 work units at input lengths 3 and 2, reported the final range guard at origin 82, and recovered after backing denial at origin 88. The linked receipt also records the changed-seed case. See `checks/direct-scans.log` and `direct-object-files.json`.

All six retained v1–v6 suites and all four original v7 programs passed in their two forms against the candidate runtime. The independent C11 caller passed from both the relocated release archive and the offline replay of the archived package on Apple M1. It denied the larger call at 278,591 work units, preserved the prior result, and succeeded at 278,592. See [the release C11 output](checks/c11-run.stdout), [the archive and link-map digests](checks/c11-sha.stdout), [the replay script](replay-c11.sh), and [the retained ABI logs](checks/retained-relink/).

The standard release CLI ran the pinned encoder command and exited 1 in checked source admission with “checked sequential scans cannot certify a nested Tail activation.” The refusal maps to `optimal-sample-used` inside the optimal controller. The run stopped before machine-code selection and produced no level-12 archive. The M1 performance gate remains unmeasured. [Cursor proof and canonical lowering](encoder-progress.md).

The prior checkpoint remains available at [its pinned commit](https://github.com/mech-lang/benchmarks/tree/9fb9cdcc759ac792fffc67ebdbe500daf406ba46/experiments/mech/mechdeflate-cranelift-v1/stabilization/route-memory/mechdeflate-library-release).
