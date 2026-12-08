# Level 6 compact history on short inputs

The short parser uses a 24 KiB history table for inputs up to 2 KiB
that reach the general match parser. Multiple four-byte hash buckets
share an entry point and retain their original bucket identity, search
order, and attempt limit. Cranelift's route forwarding needed to retain
the original route where a shared predecessor would otherwise lose a
value used by a newly introduced block parameter. The reduced verifier
case and the real source build both passed with that change. Compiling
the prior encoder with the fix produced the same native object and
worker as its measured build.

The new worker reproduced all 81 incumbent DEFLATE streams. All
streams independently decompressed to their inputs. Seventy-seven
streams were byte-identical to libdeflate and four were smaller.
The new worker and its incumbent each won 61 timings in the forward
traversal and 61 in reverse, with the same 20 losses. Each traversal
included three cycles of all six actor orders after a warmup.

| Fixture | Prior forward / reverse | Compact history forward / reverse | libdeflate forward / reverse |
| --- | ---: | ---: | ---: |
| `reymont-prefix-1024` | 24.04 / 24.08 µs | 20.98 / 21.05 µs | 13.21 / 13.20 µs |
| `prefix-natural-1024` | 24.23 / 24.31 µs | 20.95 / 20.94 µs | 13.17 / 13.05 µs |
| `prefix-natural-1048576` | 24.57 / 24.64 ms | 24.26 / 24.30 ms | 13.05 / 12.89 ms |

The paired ratios for the two 1 KiB inputs fell from 1.838× and
1.860× libdeflate time to 1.606× on both. The 1 MiB input fell
from 1.899× to 1.875× in the full comparison. The small-table route
runs only up to 2 KiB. The larger fixture's change includes native
code layout differences in the integrated build.

The focused trials kept all measurements. Stopping the byte census
at the distinct-symbol threshold made only a small difference.
Precomputing the predecessor links and padding the short source
window failed to improve the integrated compact history. The single
eight-byte compare per eligible predecessor also recovered zero
additional timing wins. The isolated short parser was timed on the
two 1 KiB inputs as a code-layout diagnostic. It is callable directly
outside the integrated dispatch range, where it has different tiny
streams and reports a checked error on empty input.

The short-route CPU samples used a build with source locations.
Integration and isolated timings used the ordinary saved profile.
No Silesia inputs were used during discovery. The Silesia run is
pending the 81-fixture speed gate.

## Replay

Use the saved [compiler patch](compiler.patch) and [profile](compiler.mcfg)
with compiler revision `c36a3306f2ffbc26e36a9c8c2bdfa3412d3a9c32`.
Build the canonical bytecode through the same Cranelift command and link
the same fixture host described in the [packed-read run](../packed-reads-and-indexing/README.md).
Regenerating bytecode from the saved Mech source also uses the shared
writer and [row-shape planner inputs](../row-geometry-trial/README.md).
A second native build reproduced the compact-history object and worker
hashes and independently decoded all 81 streams.

[Strict counts and margins](summary.json) ·
[Full and focused results](observations.json.gz) ·
[Build and replay identities](build-pins.json) ·
[Compact-history source](transport-fixed-short.mec.gz) ·
[Canonical bytecode](transport-fixed-short.mecb.gz) ·
[Verifier regression evidence](verifier-regression.json)
