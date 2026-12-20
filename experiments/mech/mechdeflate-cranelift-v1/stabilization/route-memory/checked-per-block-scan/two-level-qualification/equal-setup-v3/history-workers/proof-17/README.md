# Derive row capacity from the active range

The [compiler](https://github.com/mech-lang/mech/commit/e3497ff65e) proves the count for a single scalar range generator. Every completed visit must push exactly one value before the next iteration. Copies, scalar comparisons and Boolean operations can choose different values. A filter, nested generator or fallible computation keeps incremental growth. The first write uses the checked current range count. The original write, bounds, work, stack, lifetime and allocation checks still run.

[Integration](https://github.com/mech-lang/mech/commit/db92ba8825) and the [patch](../../call-profiles/fixture-check/check17/changes.patch) applied to 5efed31094 yield the [same Git tree](trees17.txt). [Line counts](lines.tsv) show 125 additions and five deletions in the compiler and 77 new test lines. Runtime, configuration and production Mech source did not change.

## Verification before timing

* The [allocation census](../../call-profiles/range-allocations/README.md) found 217 fewer requests on 20 of 162 inputs. [The separate fixture development run](../../call-profiles/fixture-check/results17/README.md) closed the 128-byte biased gap on this machine.
* [375 focused tests](test17c-result.log) passed. The [standalone numeric example](../../call-profiles/fixture-check/check17/checks/range17b.log) checked exact byte budgets and successful retries on eight lengths from source and bytecode. An additional filter kept incremental growth. An earlier attempt to link the Rust test binary ran out of disk space. The retry passed after identical temporary libraries were deduplicated.
* Both [tuned](17-manifest.json) and [default](default17-manifest.json) builds used [one compiler](compiler17b.sha256), [the same runtime](runtime-trial-16.log), 12 inline owner records and the original [source inputs](inputs.sha256). The regular compact-library build was stopped after checked object emission to conserve disk. [Separate linking](../link_host.py) used the emitted wrapper, header, objects and allocator. The [default instructions](default17b-instructions.txt) and [tuned instructions](../../call-profiles/fixture-check/check17/instructions.txt) changed only at Level 6.
* Both builds passed the public consumer, 8,245 capacity pairs, 24,735 preserved denials and 1,024 concurrent calls per level. See [tuned differential](differential.txt), [concurrent](shared.txt), [result lifetime](lease.txt), [public consumer](public.txt) and [default checks](checksdefault17/).
* The [alternate compressor](alttest17c.log) reproduced the serial result with a 130 maximum match, 16 KiB window and 286-symbol alphabet. Across 15,995 verified matches, the longest was 130 and the largest distance was 16,379. An [inconsistent position encoding](negative-17b.log) was refused.

The [plan](PLAN.md) applies to this M1. M3 testing and independent blind inputs remain outstanding.
