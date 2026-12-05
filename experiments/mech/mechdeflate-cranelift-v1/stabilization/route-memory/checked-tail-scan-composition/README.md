# Checked Tail scan composition

The candidate compiler commit is `0be1b1121063bf40b82f0e67485a7d450fe9899b` (tree `5e066b637024c3e4ee1f9d61e2d8a797416fc95c`). [Review the compiler changes](https://github.com/mech-lang/mech/compare/978043b621d45523ae5434a80e73373b987bae32...0be1b1121063bf40b82f0e67485a7d450fe9899b).

## Proof and compatibility passed

The pinned release CLI and all three standard Cargo test selections passed on Apple M1. The selections ran five linked-countdown tests, 22 checked-entry tests, and 23 invocation tests. See the [qualification receipt](qualification.json) and the [exact Cargo commands and logs](checks/).

The limits snapshot test captured and parsed A before replacing the path with valid B. Publication retained A's bytes and manifest digest. B has a different node limit and digest. The test also verified malformed input was refused. See [the pinned inputs and snapshot digests](pins.json).

The 325-byte witness produced identical MCCTRT08 objects from source and independently decoded bytecode. Both linked forms required 278,592 work units at input lengths three and two, preserved the previous output and work charge on native INVALID at origin 82, and recovered from a native backing denial at the final push, origin 88. The renamed generality case produced six bytes of value nine for the mixed inputs. The retained v1–v6 suites and all four original v7 programs replayed successfully in both forms on the candidate runtime. [Standard test objects and digests](normal-object-files.json) · [Retained ABI logs](checks/retained-relink/) · [Original v7 replay](checks/retained-v7.log).

The standalone C11 consumer verified the relocated release archive on Apple M1. It denied the larger call at 278,591 work units, retained the previous result and accepted the larger call at 278,592. It verified output lengths eight, thirteen and two, native INVALID at the recorded final range guard, and recovery on the same context. The frozen archive replay passed. The Apple linker inferred the platform for the compiler-generated object and completed the link. [Archive bundle](moved-two-scans.tar.gz) · [Archive, header, manifest and link-map digests](checks/c11-sha.stdout) · [Offline replay](replay-c11.sh).

## Level-12 archive refused

The standard release CLI ran the pinned encoder command and exited 1 in checked source admission with “checked sequential scans cannot certify a nested Tail activation.” The refusal maps to `optimal-sample-used` inside the optimal controller. The run stopped before machine-code selection and produced no level-12 archive. The M1 performance gate remains unmeasured. [Cursor proof and canonical lowering](encoder-progress.md).

The M1 81-fixture and 12-file Silesia timing schedule was held at the archive correctness gate. The prior checkpoint remains available at [its pinned commit](https://github.com/mech-lang/benchmarks/tree/9fb9cdcc759ac792fffc67ebdbe500daf406ba46/experiments/mech/mechdeflate-cranelift-v1/stabilization/route-memory/mechdeflate-library-release).
