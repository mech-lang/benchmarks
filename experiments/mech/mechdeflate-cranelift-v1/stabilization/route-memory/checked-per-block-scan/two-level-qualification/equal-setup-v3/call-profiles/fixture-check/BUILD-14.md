# One atomic for the leased backing

Measure check14 with the same [development protocol](PLAN.md), checked objects, compiler and consumer as [check13b](BUILD-13.md). The [patch](check14/changes.patch) applies to e089ed2305. The only additional runtime change combines the ownership count and exclusive lease flag. A context can lend the backing to at most one result. The last of the two owners frees it. The memory charge covers the new allocation layout, including its control bit. As before, a retained result forces other callers onto the ordinary path until release. No stream data are cached.

The prototype requires manual memory management. Inspect its timing on all fixtures before deciding whether the extra unsafe code is justified. Keep the same adversarial tests on future alternatives.

The [C check](lease.c) rotates context-first teardown, result-first teardown and a race between both on two threads. All three cases preserve initialized output across invalid calls on each port and verify the bytes on the consuming thread. To reproduce from the package directory, set LIB to its absolute path and run from this directory.

```sh
cc -std=c11 -Wall -Wextra -Werror -O2 -I"$LIB/include" lease.c \
   "$LIB/lib/libmechdeflate.a" -liconv -lresolv -lz -pthread -o lease
./lease
```

The [receipts](check14/checks) also cover normal calls, overlapping invocations, budget and capacity denials and concurrent initialization. These tests exercise the ownership transitions. They cannot prove race freedom.
