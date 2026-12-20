# Does the one-byte slowdown follow the length?

Use the unchanged [check23d](../check23d/pin.json), [check24f](../check24f/pin.json) and [check24g](../check24g/pin.json) M1 binaries in that order. Verify their [hashes and packet sequences](pins.txt) before timing. Run each in a fresh process and then repeat with the order of both builds and packets reversed. Use all small stored cases from lengths zero through eight at Level 6 and zero through seven at Level 12. Cross every size with zero through three prefix bytes, both exact capacity and 64 bytes. The first four packets in ascending order match the empty and one-byte inputs in the original fixture run. The second pass puts these packets last. Include every round, including startup. No change in caller, worker, library, settings or machine.

Use the original four roles, 12 rounds and 512 calls per batch. Verify prefix, inflate and complete consumption in the original worker. Independently require the exact final stored block for each case, both peers and both policies before and after timing. Record v3 and paired scores, elapsed time, total process CPU and threads. Report all 1,632 comparisons in a separate diagnostic. None of these times replaces a qualification result.

Compare the median reuse times by length and prefix length, looking for slowdowns that move with packet position, stored span, prefix or capacity. A twofold change only on one build for the same short tail would point to the host copy or its generated code. The panel varies allocation requests and order without inspecting virtual addresses. It cannot prove the hardware cause.

Run `python3 -B probe.py collect BASE raw` then `python3 -B probe.py replay raw results` from this directory, where BASE contains the pinned worker directories.
