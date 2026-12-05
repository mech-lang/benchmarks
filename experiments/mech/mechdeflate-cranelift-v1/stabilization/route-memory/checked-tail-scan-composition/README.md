# Checked Tail scan composition

The candidate compiler commit is `196cb9da68a44af653d3f325c5986493c085ec6d` (tree `2675b6049eba44c640f928d2efe7b4d1bd72ef21`). [Review the compiler changes](https://github.com/mech-lang/mech/compare/978043b621d45523ae5434a80e73373b987bae32...196cb9da68a44af653d3f325c5986493c085ec6d).

This interim handoff records the limits snapshot test, 22 focused checked-entry tests, 23 focused invocation tests, and the two nearby scan refusals. Those checks reused the pinned optimized dependency graph. The standard Cargo selections, relocated C11 archive check and retained-object checks are still running.

The linked Rust countdown selection passed all five tests. The original 325-byte scan produced identical v8 objects from source and independently decoded bytecode. Both linked forms required 278,592 work units at input lengths 3 and 2, reported the final range guard at origin 82, and recovered after backing denial at origin 88. The linked receipt also records the changed-seed case. See `checks/direct-scans.log` and `direct-object-files.json`.

A preview CLI built against the pinned optimized dependencies ran the exact encoder source, five profiles, saved configuration and finite limits. It exited 1 in checked source admission with “checked sequential scans cannot certify a nested Tail activation.” The refusal maps to `optimal-sample-used` inside the optimal controller. [Cursor proof and canonical lowering](encoder-progress.md).

An encoder archive and M1 timing results are outstanding. The prior checkpoint remains available at [its pinned commit](https://github.com/mech-lang/benchmarks/tree/9fb9cdcc759ac792fffc67ebdbe500daf406ba46/experiments/mech/mechdeflate-cranelift-v1/stabilization/route-memory/mechdeflate-library-release).
