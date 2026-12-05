# Checked countdown Tails on Apple M1

Tested Mech commit `69e16ed264c87fc28eb0fa68fb922970648ba4ab`, tree `eb8059f3938697411183c58db955a43590b91d54`, directly above #1018 at `d2a2d39741ee2ce98a9416c859305e7b7b463746`. This is executable evidence for [Mech #1019](https://github.com/mech-lang/mech/pull/1019). [Environment](environment.txt)

## Linked v7 execution

All four witnesses produced identical objects, contracts, and bytecode from source and decoded bytecode. Both emitted forms linked into the runtime-only host with zero parser or Cranelift crates. The tests recovered an entry U64, a row-length seed, and a literal seed. They exercised direct decrement, the improving-branch selection, nested private builders on the continuing path, and a terminal pass with active allocation. [Object and contract receipts](v7/source) · [Linked log](checks/countdown-linked.log)

| Case | Published U64 | Prepaid work |
| --- | ---: | ---: |
| Entry rank 2 with two child elements | 27 | 55,070 |
| Entry rank 2 with an empty child | 0 | 34,860 |
| Entry rank 0 with two child elements | 9 | 34,988 |
| Conditional decrement, improving branch | 12 | 79,042 |
| Conditional decrement, early exit | 4 | 79,042 |
| Row-length seed with nested private builders | 8 | 160,674 |
| Empty row-length seed and no continuing path | 0 | 39,718 |
| Literal seed with a successful early exit | 2 | 44,644 |

The two-element receipt uses three Tail visits and six child visits. Fixed work is 24,915, including the 7,680 metadata allowance. The nine visits at 3,315 each add 29,835. Ten pricing rounds with two prefix-copy allowances of 16 bytes add 320, for 55,070. The empty child still leaves three Tail visits, for 24,915 + 9,945 = 34,860. The test driver calculated visits and worst private payload lengths independently of the runtime evaluator.

One unit short consumed zero work and incurred no allocation or publication. The maximum U64 rank returned `ResourceOverflow` with zero debit and no publication or native entry. The checked subtraction at zero reached native status 1 at canonical site 24, retained its 44,644 work debit, and freed all 1,136 bytes allocated by the failing call.

The late growth denial reached status 103426 at canonical push site 23, prepaid 126,845 work, and released all 1,280 bytes allocated. With only 32 bytes of payload headroom, five private 32-byte backings could be allocated in succession because the preceding activations released theirs. The earlier v5 row remained readable with its 32-byte charge. Retrying the same inputs on the same account, meter, and output slot published U64 25 and released the old row, leaving zero retained bytes. [Linked log](checks/countdown-linked.log)

## Retained compatibility

The verification first checked the pinned artifact hashes and executed all 106 original v1–v6 objects against the candidate runtime. All 258 v1–v5 files and 48 v6 object, bytecode, and metadata files then re-emitted byte for byte. The historical v6 call-schedule hashes are recorded separately from the corrected schedules used for execution. [Checks and logs](checks) · [File receipts](compatibility.json) · [Corrected schedules](corrected-parent-v6)

The corrected schedules were emitted by the preserved #1018 test executable from `d2a2d39741ee2ce98a9416c859305e7b7b463746`, tree `b433710099811d5f2bc009f389cbc35066be04ce`. Its executable SHA-256 is `51484bb56ab832b339d9a04f086ce3a4a343a3e02b084409927920b0a47e5179`. The re-export matched the frozen v6 object, bytecode, and metadata files, and replaced only the test schedules. Both corrected schedule files have SHA-256 `dd9f7fcdbf38c4377b242eb040b6482ade2c2b80be1f43ba63246691f45cba49`. [Parent re-export log](corrected-parent-v6/parent-export.log)

## Maintained encoder

Source and decoded bytecode produced equal canonical inventories. The inventory still contains **125 collection occurrences**, with **107** assigned to the six nearest enclosing Tail parents. No child work bound was composed through all ancestors. The complete encoder was refused at checked admission because it has multiple reachable Tails. [Canonical inventory](encoder-admission-inventory.json) · [Canonical recurrence excerpts](encoder-recurrences.log)

| Tail ID | Occurrences | Recovered seed and latch updates | Local countdown | Composed through all ancestors |
| --- | ---: | --- | --- | ---: |
| 26 | 1 | Lanes 23 and 24 seed at 258 and reach wrapping subtraction at site 2566. Lane 50 starts at zero and reaches checked addition at site 5245. | Unproved at latch 982. No lane guarantees the exact checked decrement. | 0 |
| 34 | 1 | No entry-resolved seed was recovered. Lanes 23 and 24 reach unchanged values and wrapping subtraction at site 2566. | Unproved at latch 2543. Unchanged and wrapping updates remain possible. | 0 |
| 55 | 84 | Lanes 38 and 39 seed at 258 and reach wrapping subtraction at site 7642. Lane 40 seeds at zero and reaches a checked subtraction inside Tail 59 with a computed stride and alternate definitions. Lane 95 starts at zero and reaches addition. | Unproved at latch 5850. No exact current-rank decrement reaches every latch. | 0 |
| 59 | 1 | Lanes 56 and 57 seed at zero. Lane 56 can remain unchanged or receive a wrapping increment at site 10054. Lane 50 can remain unchanged or receive checked addition at site 10321. | Unproved at latch 6058. The latch alternatives do not agree on a checked decrement. | 0 |
| 67 | 1 | No entry-resolved seed was recovered. Lanes 23 and 24 reach unchanged values or wrapping subtraction at site 7642. | Unproved at latch 7619. Unchanged and wrapping updates remain possible. | 0 |
| 202 | 19 | Lane 51 starts at literal 10. Site 27916 subtracts literal one from the current lane, and the true continuation at site 27930 selects that alternative. | Proved locally. Tail 55 still encloses it. | 0 |

Tail 202 matches the maintained optimizer recurrence. The only recovered literal-10 seed is lane 51. Canonical site 27912 branches on the improving value, site 27916 computes its checked decrement, and site 27920 supplies the same rank unchanged on the other arm. Sites 27928–27930 test the selected value for nonzero and conjoin it with the same improving value. The true branch reaches latch 20451. This establishes progress for that Tail alone. Child work, ancestor visits, and complete-entry admission are separate obligations.

**Next proof obligation.** Establish finite progress for Tail 55's outer block traversal across its successful latch paths. That would remove an ancestor dependency for 105 of the 107 occurrences, including the 19 under Tail 202. This count measures scope of the dependency and leaves child cost and complete-entry admission to their own proofs.

## Validation commands

| Release selection | Passed | Evidence |
| --- | ---: | --- |
| Checked entry and selected mutation | 22 | [Log](checks/checked-entry.log) |
| Public invocation and binding | 22 | [Log](checks/public-invocation.log) |
| v7 source, decoded, linked, and focused refusals | 3 | [Log](checks/countdown-linked.log) |
| v6 composition refusals | 1 | [Log](checks/composition-refusals.log) |
| Encoder inventory | 1 | [Log](checks/inventory.log) |
| Historical retained and re-emitted linked checks | 12 | [Logs](checks) |

The check directory includes the executed commands and exit codes. The runtime-only feature check, source diff, module layout, native codegen contract, and unsafe boundary audit also passed. [Runtime-only log](checks/runtime-only.log) · [Repository checks](checks)

To replay the release checks, place the tested Mech checkout in `compiler` and the benchmark checkout with the frozen parent record in `benchmarks` under a shared working directory. Copy [the validation driver](validate-v7.sh) and [the byte comparison helper](v7-compatibility.py) into that working directory. Place [the corrected schedules](corrected-parent-v6) in its `v7-receipts` folder, then run the driver with Bash. The check commands and outputs will be written in that same evidence folder. The [canonical recurrence extractor](v7-encoder-recurrences.rs) uses the same compiler checkout and source assembly.
