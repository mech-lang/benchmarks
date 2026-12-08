# Two-word match extension on Apple M1

The match extender compares two full eight-byte words when the checked
window has room for both. The eager variant reads both pairs of words
before checking either result. The sequential variant reads the second
pair only if the first one matches. Both return the first differing byte
and use the existing extender for a shorter tail. The model checked
64,770 mismatch and extent pairs for each variant.

Both native builds reproduced all 81 fixture streams and destination
prefixes, including the seven smaller streams. All 12 Silesia streams
matched pinned libdeflate byte for byte after independent inflation.

Each traversal timed dickens, mozilla, nci, webster, and x-ray in all six
actor orders. The control uses the previous Mech source and unweighted
register allocation with the parser in the entry function.

| Build | Mech | Paired Mech | libdeflate | Change vs Mech |
| --- | ---: | ---: | ---: | ---: |
| Sequential | 1.771988 s | 1.770414 s | 1.249105 s | +0.09% |
| Eager | 1.760816 s | 1.771344 s | 1.248975 s | −0.59% |

Eager extension took 0.56% less time in forward order and 0.63%
less time in reverse order.

[Screen totals and pins](summary.json) · [Raw timings and stream checks](observations.json.gz)
· [Build inputs](sources.tar.gz) · [Extension model](check-extension.py)

## Eager extension in the separately compiled parser

The corresponding checked parser entry and continuation were identified
by their local CFG shape. The emitter checked the new region, including
the same 62 captured words and 10 results. The whole executable
preserved all 93 reference streams and all destination prefixes.

| Full Silesia | Eager extension | Paired Mech | libdeflate |
| --- | ---: | ---: | ---: |
| Mean of both traversal totals | 2.619922 s | 2.596678 s | 1.874699 s |

The build won 81/81 fixtures in both directions, with 74 identical
and seven smaller streams. It matched all 12 Silesia streams at
67,509,984 bytes. It took 0.90% longer than paired Mech across Silesia.
The 2.598124 s separately compiled parser remains the qualified build.

[Full timings and pins](full-outlined-summary.json)
· [Raw timing blocks and stream checks](full-outlined-observations.json.gz)
· [Build inputs](outlined-inputs.tar.gz) · [Matched region](matched-boundaries.json)
