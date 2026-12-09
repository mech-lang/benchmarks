# Two-level MechDeflate packaging checkpoint

The compiler release branch includes the two-level static library command. Each module is checked with its own saved configuration and compile limits. The archive links one runtime and allocator. The context binds its selected module and source-port order at creation, and the original constructor selects Level 12. [Compiler and tree](compiler-revision.txt) · [Packaging commit](packaging-compiler-revision.txt)

The standard release CLI emitted the unchanged sampler, reducer and append witness. The outside C11 program ran after relocation and verified empty input, input beyond the sample cap, prefix and alias preservation, work and backing denial, same-context retry, and release. Start from the published compiler and use the `emit-witness` replay mode to reproduce the run. [Witness manifest, digests and C11 log](standard-cli-release/witness/)

The standard release CLI also linked the witness and a different checked marker module with reversed input ports into one arm64 archive. An outside C11 program verified the default constructor, both explicit levels, an unsupported level with a cleared output pointer, interleaved calls, and result release. Both public benchmark drivers linked to the same control archive digest. These modules exercise dispatch and ownership. Production compression and timing require the two frozen encoders to pass the proofs below. [Control manifest, link maps and execution](standard-cli-release/binding-control/) · [Outside consumer](two-level-binding-consumer.c) · [Driver sources](../public-drivers/) · [Earlier isolated link](binding-control-manifest.json)

The standard full-catalog release CLI built on the M1 from the pinned starting tree in 56 minutes and 19 seconds. Its replay matched the expected earlier witness, Level 6 window and Level 12 scan refusals. [Build and exact refusals](standard-cli-checkpoint/)

## Frozen source builds

The standard release CLI rebuilt from the clean successor tree. Both frozen encoder builds and the combined release command reached checked admission. The review points below are from the full-catalog CLI as well as the isolated emitter. The combined command exited before assembly. [Successor executable and CLI reports](standard-cli-release/)

| Level | First open proof | Required fact |
| --- | --- | --- |
| 6 | `optimal-build-parse-alphabet` at source line 2,472 and lowered edge 1534 → 1533 | Compose the three guarded alphabet visits with their nested Huffman builder ownership and work. The literal tally at 1418 → 1417 has a finite span of 65,535 and carries the updated private U32 row. |
| 12 | `optimal-block-loop` at source line 609 and lowered edge 476 → 475 | Tie the guarded cache read to the latest successful match write and prove the decoded skip fits the remaining input on 2158 → 2481. Carry the scanned position across ordinary continuation and rewind. |

The Level 12 report records the guard at 1944, header replacement at 2094, fresh and reused decrements at 2106 and 2114, and the actual nonzero continuation. The sampler still attributes exactly read 435. The reduction keeps the 256 reads, 256 increments, one read-free terminal visit, and the 65,280 upper bound. [Level 6](level6-report.json.gz) · [Level 12](level12-report.json.gz) · [Successful witness](witness-report.json.gz) · [Minimized alphabet activation](alphabet_activation.mec) · [Minimized Level 12 scan](https://github.com/mech-lang/mech/blob/651e893c67e2d47e7f78470772ab3596c5847085/hosts/gpu/tests/fixtures/native/deflate-block-scan-witness.mec)

Fifteen focused tests and the limits snapshot passed in the isolated harness. All 50 prior regressions were freshly run in that harness. They include 22 checked-entry, 23 invocation and five linked countdown tests. All 12 freshly emitted v8 digests matched the sealed map. The sealed verifier rejected wrong reads and incorrect digests. [Focused tests](focused-tests.log.gz) · [Checked entry](normal-checked-entry-fresh.log.gz) · [Invocation](normal-invocation-fresh.log.gz) · [Limits snapshot](limits-snapshot-fresh.log.gz) · [Linked countdown](normal-countdown-fresh.log.gz) · [Fresh v8 digests](fresh-v8-digests.json) · [Sealed verifier](sealed-v8-verifier.json)

Keep integration through #1002 on hold. The two production modules have no combined archive digest and the M1 timing campaigns have no new results. The clean compiler and pinned source inputs can be replayed with the existing `checkpoint` and `emit-witness` modes. The one-command product path is `bash libraries/mechdeflate/build-two-level.sh /path/to/mech /path/to/combined-package`. [Replay](../replay-candidate.sh)
