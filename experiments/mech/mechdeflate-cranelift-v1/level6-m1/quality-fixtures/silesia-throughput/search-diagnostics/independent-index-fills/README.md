# Separate short and long history fills on Apple M1

The three- and four-byte history entries occupy disjoint ranges in
both rows. These builds fill one range at a time, preserving the
order of positions within each range. The model compared both orders
with the interleaved fill across 112,446 positions and epoch rebases.

Both native builds independently inflated all 81 fixtures and
12 Silesia files, preserved their destination prefixes and matched
the qualified streams. The Silesia total was 67,509,984 bytes.
Each direction used all six actor orders on dickens, mozilla, nci,
webster, and x-ray. The control used the previous Mech source and
unweighted register allocation with the parser in the entry function.

| Fill order | Mech | Paired Mech | libdeflate | Change vs Mech |
| --- | ---: | ---: | ---: | ---: |
| Three-byte first | 2.159816 s | 1.770639 s | 1.250124 s | +21.98% |
| Four-byte first | 2.165151 s | 1.773116 s | 1.255204 s | +22.11% |

[Screen totals and pins](summary.json) · [Raw timings and stream checks](observations.json.gz)
· [Build inputs](sources.tar.gz) · [Layout model](check-layout.py)
