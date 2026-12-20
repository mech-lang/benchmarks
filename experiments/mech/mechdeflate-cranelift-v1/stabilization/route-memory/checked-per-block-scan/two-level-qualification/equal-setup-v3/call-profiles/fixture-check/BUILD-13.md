# Fixed program objects and two runtime variants

Measure check13, then check13b. Both variants use the [candidate 12 compiler](../../native12.json) and its checked machine code. They move port permutation to context construction and represent the initial debit as three integers. The same identity counter, active scope guard and work maximum apply. Empty loans still have no occupied range and nonempty loans are checked against both the context and the result. The [patch](check13b/changes.patch) applies to e089ed2305. For check13 retain the original inline attribute on try_append. For check13b force inlining at that site. No program, flags, bounds or peer changes.

Each directory contains the static library manifest, worker receipt, tests and pre-measurement pin. Only the runtime and generated host use the changed Rust sources here. A release compiler with an embedded host template requires a new build.
