# Final compiler checks

The compiler revision in this directory ran 18 focused source and decoded tests with the isolated intrinsic catalog, including the alphabet counts and rejected phase arguments, packed symbol gathering and sorting, guarded match-cache origin, over-limit writes, and over-wide reuse. The source and decoded frozen scan both establish the bounded reused payload and the nonzero transition.

The checked-entry and invocation test executables passed 23 tests each. This includes the new numerical test that charges per-phase child work for each enclosing activation. Five linked countdown regressions passed in the isolated harness with runtime-only Cargo hosts. A separate packaging harness passed the compiler-limit snapshot test. The boundary audit passed on the clean checkout.

The 12 newly emitted v8 digests matched the sealed reference. The sealed verifier rejected an incorrect attributed read, an additional read, and equal incorrect object digests. The command files and SHA-256 list identify the harnesses and executables used for the replay.
