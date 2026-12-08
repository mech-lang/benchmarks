# Level 6 input views and sampled suffix dispatch on Apple M1

The compiler experiment follows every full-view copy back to the
same byte input. It reuses the entry pointer, extent and layout
with the existing index and window bounds. It detected one source
input, 173 copies and 224 packed reads in the Level 6 program. The
control, typed and runtime-checked modes produced the exact
qualified native object and linked encoder.

An independently linked witness exercised 774 cases with row,
column and rectangular backing, including exact and short windows.
The two compiler builds agreed on every returned word and error.
The expected words used Mech's column-major logical order on
row-major backing. [Compiler patch](borrow-entry-byte-views.patch) ·
[Native emission driver](emit-variants.py) · [Witness checks](check-witness.py) ·
[Shape injection shim](witness-view.c)

A separate build recorded the association between instruction
offsets and source operations. Two leading reported leaf offsets
in `mr` and `webster` resolve to enum-ordinal comparisons at the
two suffix-loop instances. `sao` and `mozilla` also reported one of
these addresses. The leading `x-ray` addresses are stack reloads
between mapped instructions. The samples use the source-location
build and serve as a locator for the measured operations.

[Binary identities, witness results, samples and source locations](observations.json.gz) ·
[Qualified worker](../../window-suffix-monotone/README.md)

Five provenance tests passed, including copies that merge from
different sources and cycles with no input. The mapped worker
also reproduced all 81 qualified fixture streams and prefixes.
[Provenance test output](provenance-tests.log) ·
[Mapped worker fixture checks](mapped-worker-fixtures.json)

The later source-location build retained all qualified optimizations and
reproduced the qualified binary. Its input-bound reloads lead the
reported offsets on all 12 Silesia files. [Exact qualified source map](../qualified-source-map/README.md)
