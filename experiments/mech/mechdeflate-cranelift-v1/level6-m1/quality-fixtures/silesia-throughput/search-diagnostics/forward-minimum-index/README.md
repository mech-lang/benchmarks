# Content-selected long match index

The diagnostic chooses the leftmost minimum two-byte value in each
four-position lookahead. It hashes eight bytes at that position and stores
the two most recent anchors. Corresponding matches have the same offset
before their anchors. The search checks the backward distance and compares
the actual bytes before using a candidate. The repeated selection of the
same anchor reuses the previous lookup.

The replacement variant uses the anchor index in place of the five- and
eight-byte tables. The supplemental variant keeps both tables. Each
variant passed independent raw inflation and destination-prefix checks
for all 81 fixtures and 12 Silesia inputs. These are C diagnostics.

| Variant | Candidate time | Shallow control | Pinned libdeflate | Candidate / libdeflate | Bytes | Size passes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Replacement | 4.157047 s | 2.996319 s | 2.637255 s | 1.5763× | 67,965,952 | 1/12 |
| Supplemental | 4.781705 s | 2.815894 s | 2.535227 s | 1.8861× | 67,718,321 | 2/12 |

Each traversal used all six actor orders. The totals average the sums of
the per-file medians. Control timings varied across traversals. Both
variants took longer than their paired shallow control in both directions.
Pinned libdeflate produced 67,509,984 bytes. The supplemental variant
saved 240,733 bytes against the shallow control and exceeded libdeflate
by 208,337 bytes.

[Summary and pins](summary.json) · [Timing blocks and verification](observations.json.gz)
· [Builder](build.py) · [Verifier](verify.py)
