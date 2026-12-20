# Page predictions and full-file timing on M1

The before run uses the published [candidate 3](../native3.json) and its [frozen equal-setup results](../results/m1-native3/ledger.csv). Its worker proposes the last observed scan threshold. The next candidate will use native code compiled from the sampled threshold calculation and from both source query decisions. Require those calls to be present in the checked object. Recheck live floor equality on each pin and again on each application. Require byte-identical output for both levels.

Keep counters out of timed binaries. Apply [the same diagnostic edits](instrument_pages.py) to isolated copies of both runtime trees. Use the two original checked objects from the respective build, the same linked allocator and the same consumer on both sides. The [counter driver](count.py) runs three separate processes per Level 6 file in published order, checking the original input and output digests and inflation. Retain each process log and counter vector. Pinning and publication depend on scheduling. Compare sums over the three repetitions, with denominators on both sides.

* A publication with a nonzero ready word counts once as a prepared page. A fill with no ready word is reported separately.
* A rejection means a resident, prepared page disagreed with the live scan on at least one pin. Count the page once. Also count every rejected pin, including repeated attempts. A page can be accepted on one pin and rejected on another. Report that intersection and the number rejected on every observed pin.
* A missing or late slot has no current prediction to compare. Count those pin attempts separately. A prepared page never requested by a valid pin is outside the acceptance and rejection counts. These measurements concern the floor gate. A passing pin does not imply the whole page was consumed.

Run the unchanged [full v3 protocol](../PLAN.md) with the uninstrumented candidate in a new folder, after freezing all hashes. Retain every fixture, alternating diagnostic and full file, including slower times and losses. For each of the twelve Silesia files show the median before, after, signed change and paired libdeflate median for each level and each setup policy. Include process CPU, thread counts and the raw observations. Keep the earlier unequal-setup archives unchanged. This test is specific to the M1.

## Counter host correction

The first independent diagnostic link omitted the package builder's
`MECH_INLINE_OWNER_RECORDS=12` when building the runtime. The resulting host
(default one record) correctly refused the existing checked module during
context creation. No input was compressed. The [initial receipt](before.sha256)
and [first](failed-invoke/raw.txt) and [diagnostic](second/raw.txt) attempts
are retained. Use the package builder's record count for both counter hosts.
The driver now identifies which API returned a nonzero status. No ABI,
work, memory or stack checks changed.

## Recheck under matched load

The first successful baseline count overlapped with compilation. Retain it as
`before`. Run `after-6b` followed by `repeat-before` with no overlapping
builds. Use the latter two for the matched comparison. Include the first
baseline as a check on scheduling variation. Each counter process must bind
the checked objects without changing the ABI check. The new Level 6 module
must reference `mech_compact_with_prepared_matches_v3`.

For a disk-constrained build, the timed consumer may use an independent
runtime link. Record its receipt as a diagnostic link and preserve the
compiler-produced objects. The counter runtime must never be timed.
