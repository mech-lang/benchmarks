# Two-level MechDeflate packaging checkpoint

The compiler release branch includes the two-level static library command. Each module is checked with its own saved configuration and compile limits. The archive links one runtime and allocator. The context binds its selected module and source-port order at creation, and the original constructor selects Level 12. [Compiler and tree](compiler-revision.txt) · [Packaging commit](packaging-compiler-revision.txt)

The isolated packager linked the two-loan witness and a different checked marker module with reversed input ports into one arm64 archive. A relocated outside C11 program verified the default constructor, both explicit levels, an unsupported level with a cleared output pointer, interleaved calls, and result release. These modules exercise dispatch and ownership. The production encoders need the proofs below before the archive can be qualified for compression. [Control manifest](binding-control-manifest.json) · [Archive digest](binding-control-archive.sha256) · [Outside consumer](two-level-binding-consumer.c) · [Execution log](binding-control-consumer.log)

Both public benchmark drivers linked to the same control archive digest. The fixture worker still verifies the exact stream and independently inflates it outside the timed call. The Silesia worker loads the file before signalling readiness. The timings on a two-encoder release archive are pending. [Driver sources and link command](../public-drivers/) · [Control link digests](driver-control-link.sha256)

## Frozen source builds

| Level | First open proof | Required fact |
| --- | --- | --- |
| 6 | `optimal-build-parse-alphabet` at source line 2,472 and lowered edge 1534 → 1533 | Compose the three guarded alphabet visits with their nested Huffman builder ownership and work. The literal tally at 1418 → 1417 has a finite span of 65,535 and carries the updated private U32 row. |
| 12 | `optimal-block-loop` at source line 609 and lowered edge 476 → 475 | Tie the guarded cache read to the latest successful match write and prove the decoded skip fits the remaining input on 2158 → 2481. Carry the scanned position across ordinary continuation and rewind. |

The Level 12 report records the guard at 1944, header replacement at 2094, fresh and reused decrements at 2106 and 2114, and the actual nonzero continuation. The sampler still attributes exactly read 435. The reduction keeps the 256 reads, 256 increments, one read-free terminal visit, and the 65,280 upper bound. [Level 6](level6-report.json.gz) · [Level 12](level12-report.json.gz) · [Successful witness](witness-report.json.gz)

Fifteen focused tests and the limits snapshot passed in the isolated harness. The 22 checked-entry and 23 invocation regressions were freshly run in that harness. The sealed v8 verifier checked the retained map and rejected wrong reads and wrong digests. [Focused tests](focused-tests.log.gz) · [Checked entry](normal-checked-entry-fresh.log.gz) · [Invocation](normal-invocation-fresh.log.gz) · [Limits snapshot](limits-snapshot-fresh.log.gz) · [Sealed verifier](sealed-v8-verifier.json)

Keep integration through #1002 on hold. The clean compiler and pinned source inputs can be replayed with the existing `checkpoint` and `emit-witness` modes. The one-command product path is `bash libraries/mechdeflate/build-two-level.sh /path/to/mech /path/to/combined-package`. [Replay](../replay-candidate.sh)
