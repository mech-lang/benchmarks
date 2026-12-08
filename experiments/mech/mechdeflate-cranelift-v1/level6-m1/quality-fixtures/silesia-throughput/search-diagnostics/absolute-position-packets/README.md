# Level 6 predecessor packets with epoch-relative positions

A hash bucket holds the latest positions for its four-byte key. The
index copies the bucket into the link row before inserting the current
position. During a search, the encoder converts the stored positions
to distances using the epoch of the position that supplied the packet.
This transfers the distance arithmetic from window preparation to
visited candidates. The timestamp variant keeps three positions and
rebases a bucket on its next use after an epoch change.

| Layout | Mech seconds | Paired incumbent seconds | Elapsed change |
| --- | ---: | ---: | ---: |
| Two positions | 0.492995 | 0.396383 | +24.37% |
| Four positions | 0.457071 | 0.396391 | +15.31% |
| Three positions and an epoch stamp | 0.585265 | 0.396716 | +47.53% |

The screen timed `dickens`, `x-ray`, and `xml` in all six actor
orders for both traversals. The table averages the forward and reverse
sums of per-file medians. All three screened streams matched pinned
libdeflate. Each build independently inflated every fixture and
reproduced all 81 incumbent streams and destination prefixes.

The position model checked seed use and search order across three
32 KiB boundaries. The stamp model compared 786,450 searches with
absolute predecessor order across two complete timestamp wraps.

Samples of the vector head-table rebase during `xml` rose from
12 in the qualified worker to 49 in the four-position worker.
The compact entry accounted for 644 and 632 samples, respectively.
Its leading reported offsets in the packet worker include conditional
checks before the candidate reads. The profiles use one-second
sampling windows. The paired timings above come from separate runs.

[Paired times and sample counts](summary.json) ·
[Raw observations, object identities, and sources](observations.json.gz) ·
[Position packet generator](prepare-absolute-packets.py) ·
[Stamped packet generator](prepare-stamped-packets.py) ·
[Position order model](check-index.py) · [Timestamp wrap model](check-stamps.py) ·
[Vector rebase build](../packed-rebase-vector-observations.json.gz) ·
[Qualified run](../../window-suffix-monotone/README.md)
