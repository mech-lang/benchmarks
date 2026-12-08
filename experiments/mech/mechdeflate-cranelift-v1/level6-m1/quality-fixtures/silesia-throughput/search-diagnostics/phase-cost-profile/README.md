# Level 6 phase costs on Apple M1

The qualified byte-matching Mech build took 2.833 s over all 12 Silesia
files, or 1.512× the 1.874 s of pinned libdeflate in the same run.
Both produced the same 67,509,984 bytes. Mech also won all 81 fixtures
in both orders, with 74 identical streams and seven smaller ones.
[Qualified run and rebuild](../../window-suffix-monotone/README.md)

The earlier 1.069 s Mech build took 0.567× the 1.885 s of pinned
libdeflate in its run. It kept one recent position in each four-byte
hash bucket and could skip candidate positions on large inputs. It
produced 79,398,819 bytes, 17.61% more than libdeflate. The byte-matching
version uses a three-byte index, searches older four-byte candidates,
and considers the next position before accepting a match.
[Earlier run and source](../../../../silesia-holdout-7/README.md)

Each worker was sampled for two seconds per input after warmup. The
stripped profiling copies had the same machine code as the pinned
workers and reproduced their streams. The C debug builds reproduced
the timed text sections byte for byte. Reported instruction offsets
were grouped by source region and weighted by each file's measured
encoder time. These are sample-based estimates.

| Estimated phase time | Qualified Mech | Pinned libdeflate | C four-predecessor diagnostic |
| --- | ---: | ---: | ---: |
| Index preparation | 0.448 s | 0.217 s | 0.416 s |
| Parsing and match search | 1.832 s | 1.414 s | 1.067 s |
| Codebooks and output | 0.269 s | 0.130 s | 0.127 s |
| Other or unmapped | 0.284 s | 0.113 s | 0.031 s |
| Reference elapsed time | 2.833 s | 1.874 s | 1.640 s |

Indexing, parsing, and search account for about 80% of the qualified
Mech runtime. Parsing and search include the lookahead and nearby
token bookkeeping. The C diagnostic ran against its own paired
libdeflate control and took 0.875× that control's time, with the
same output on all 12 files.
[Paired C timings](../packet-suffix-trials-summary.json) ·
[Earlier exact Mech source map](../qualified-source-map/README.md)

[Phase estimates and raw instruction counts](breakdown.json.gz) ·
[Mech source locations](mech-locations.json.gz) ·
[All 36 sample records and pins](samples.tar.gz) ·
[Sampling driver](profile-pc.py) · [Mech source mapping](map-pcs.py) ·
[Phase attribution](phase-breakdown.py)

## Interior window trial

At positions at least 32,767 bytes into the input and at or before
the admitted suffix, each live backward distance fits both read
positions. The trial uses this to remove a suffix-distance branch
from the interior loop. The original path handles other positions.

It reproduced all 81 incumbent fixture streams and destination
prefixes. The screen preserved the four Silesia streams byte for
byte after independent inflation and destination-prefix verification.
One complete cycle of the six actor orders was collected in each
traversal for mr, sao, webster, and x-ray.

| Four-file traversal | Candidate | Qualified Mech | Pinned libdeflate | Candidate / libdeflate |
| --- | ---: | ---: | ---: | ---: |
| Forward | 1.106238 s | 1.084581 s | 0.715617 s | 1.546× |
| Reverse | 1.090215 s | 1.069911 s | 0.704527 s | 1.547× |

The candidate took about 1.9% to 2.0% more time than the qualified
worker. The qualified worker remains the 2.833 s build.

[Trial source, settings, canonical bytecode, and observations](interior-window.tar.gz) ·
[Build identities](interior-window-pins.json) ·
[Trial generator](prepare-interior.py)
