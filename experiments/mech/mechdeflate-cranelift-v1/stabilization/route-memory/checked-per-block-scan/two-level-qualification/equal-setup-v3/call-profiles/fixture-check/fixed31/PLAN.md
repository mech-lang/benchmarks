# Check fixed-view index proofs on Apple M1

Can one check of the initialized table length replace repeated reads and writes in the [sampled 1 KiB text loop](../../text-samples/README.md)? The [source-only prototype](source/change.patch) recovered a bound, but the [emitted code](source/inner.s) still tested seven halfword access indices individually. Keep that prototype as an untimed control. [Its counts](source/counts.csv) include the additional general body that became necessary after the vector and general versions diverged.

## Proof and builds

Apply [the implementation](../check31/change.patch) and [the tests](test.patch) to [cec8de0b83](https://github.com/mech-lang/mech/commit/cec8de0b834b7a33e60e8fecde2e81ab56857f7b). The opt-in mode considers initialized lengths of fixed writable views in a locally dispatched vector alternative. The shape at a checked source operation limits the proposed entry tests. The Cranelift pass finds a unique immutable packet length and a proven unsigned upper bound on the actual index. It uses checked arithmetic for strict comparisons. Before executing the vector body, the caller compares the current length to the required floor. A smaller view takes the original general body. An unknown range retains its own check. Unit-dimension proofs cannot discard the separate length guard. Shared functions and worker callbacks that can bypass local dispatch are ineligible.

Use the [fixed view setting](../check31/config.patch) alone and [with the previous comparison reuse settings](../check31-pair/config.patch). The Mech programs, native resource limits, C peer, public header, allocator, Level 12 object, worker and build 28 runtime stay unchanged. Only the Level 6 object may differ among linked input hashes. Build the same sources with the original default and tuned configurations and compare both objects, the public header and the Rust wrapper byte for byte. Repeat the alternate 130-byte maximum match and 16 KiB window build with its serial control. Verify both streams and the observed worker counts. Check native tests with overflow checks and debug assertions, the public consumer, capacity edge cases, refusals with retained output and shared-context races before timing.

## Timing

Freeze everything before timing. Use the four pinned workers in this order on the M1.

1. [Tuned 28](../../../native28.json)
2. [Fixed views](../check31/pin.json)
3. [Fixed views with comparison reuse](../check31-pair/pin.json)
4. [Default 28](../../../nativedefault28.json)

Run every fixture and alternating control once in the published order. Reverse the build and case orders and run them again. Use the [existing matched worker](../../../paired.c) unchanged with rotating roles and all twelve rounds. Keep timing exclusive of other builds, tests and measurements. Check the frozen workers before and after. Preserve all inputs, output digests, stream and inflation checks, CPU including workers, elapsed time, thread counts, losses and refusals. Use [v3](../../../PLAN.md) and the paired-round audit, without selecting the better pass.

Report 2,624 results and 1,968 changes with comparisons against tuned 28 and between the two candidates. Highlight both 1 KiB text inputs and the 4 and 8 KiB controls. Check freshly created contexts and full fixture counts even when reuse improves. An isolated faster time cannot close the task. Qualification requires all fixtures and full Silesia files under both policies, both machines and independent review.

[The build audit](audit.py) checks the unchanged link components against build 28, the two new compiler and worker identities and the original configuration outputs. The [recorded checks](audit.log) include the guards in each function. [Native test results](test31-result.log) and [alternate compressor checks](alternate-test.log) precede timing. Archive emission logs end at the intentional stop between checked object generation and separate host linkage. This preserves the identical runtime in both candidates.

## Replay

From this directory run the following commands with fresh output folders. Both replays must match the collected tables byte for byte.

```sh
python3 -B audit.py
python3 -B compare.py collect "$BUILD_ROOT" "$FIXTURE_STAGE" raw
python3 -B compare.py replay raw results
python3 -B compare.py replay raw audit
diff -rq results audit
python3 -B report.py > regenerated.md
```

[Static comparison](counts.py) pairs exact symbol names. Keep both the general and the vector body when an optimized version diverges. A newly emitted general function increases code size even when the hot vector loop gets smaller.
