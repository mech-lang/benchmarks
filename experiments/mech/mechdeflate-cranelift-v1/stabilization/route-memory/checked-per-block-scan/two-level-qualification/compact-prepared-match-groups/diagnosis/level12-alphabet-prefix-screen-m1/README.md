# Level 12 alphabet prefix comparison on Apple M1

The experimental encoder uses a checked byte table to scan the first 128
bytes. Eighty distinct values decide the minimum-match threshold for the
full sample. Other prefixes use the original complete scan.

The comparison archive has the standard archive's 613 other members,
including the identical Level 6 object. The checked Level 12 candidate
replaces the one Level 12 member. The standard release recipe was not run
for this candidate.

The 16 KiB random fixture won both directions. In forward order the 8 KiB
random fixture, 16 KiB distribution change, and 1 KiB natural prefix lost
against libdeflate. Every timed output matched its expected stream and
passed independent inflation. The tables and raw samples retain all losses.
[Timings](timings.md) · [CSV](timings.csv) · [Pinned inputs](pins.json)

Use the source patch on Mech revision
`9637b30a341a1391f1269c11d2cbc5bd83668a6d` to reproduce the experiment.
The compile record and matching phase profiles describe the checked build.
[Patch](source.patch.gz) · [Compile log](compile.log.gz) · [Member comparison](member-comparison.json)
