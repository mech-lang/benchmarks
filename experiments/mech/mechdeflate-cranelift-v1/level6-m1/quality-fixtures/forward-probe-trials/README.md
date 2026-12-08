# Level 6 forward match probes and recent positions on the M1

The three-position dictionary passed the byte-identity or smaller
check on all 81 regular fixtures. It produced **2,545,471 bytes**,
10,451 fewer than pinned libdeflate Level 6 and 2,315 fewer than the
previous forward parser. Independent decoding matched the full input
and verified each destination prefix.

The most recent full speed baseline recorded **61 wins in both
traversals**. Every trial in this round timed the 20 remaining losses
and six winning controls. Each trial used three cycles of all six
actor orders in each traversal after a warmup. Every one of the
20 losses remained above libdeflate time in at least one traversal.
[Full speed baseline](../short-encoding-cost-trials/README.md)
· [All margins and stream sizes](summary.json)
· [Raw timing blocks and stream checks](observations.json.gz)

| Forward-parser trial | Total bytes on 81 fixtures | 1 MiB text bytes | Mech ms forward / reverse | libdeflate ms forward / reverse | Paired time over libdeflate |
| --- | ---: | ---: | ---: | ---: | ---: |
| Gated five- and eight-byte lookups | 2,547,786 | 288,501 | 42.028 / 41.875 | 12.814 / 12.828 | 3.266× |
| Alternate probes within long matches | 2,548,758 | 289,084 | 39.637 / 39.645 | 12.866 / 12.903 | 3.074× |
| Three recent positions and an eight-byte lookup | 2,545,471 | 287,324 | 52.940 / 52.928 | 12.966 / 12.880 | 4.097× |
| Three recent positions with full match lengths | 2,550,198 | 290,254 | 42.490 / 42.392 | 12.845 / 12.993 | 3.284× |
| Three recent positions with one shortening | 2,546,732 | 288,133 | 46.969 / 46.981 | 12.852 / 12.826 | 3.656× |

Libdeflate wrote 2,555,922 bytes in total and 293,564 bytes on the
1 MiB text fixture. The earlier forward parser took about **2.96×**
libdeflate time in the five paired comparisons.

The hash model reproduced the previous forward parser's native
token sequence and compressed bit counts on five inputs. On the
1 MiB text fixture, it identified 677,503 redundant five-byte
lookups and 348,439 redundant eight-byte lookups. The native gating
trial reproduced all 81 earlier forward streams. The alternate-probe
trial retained every dictionary write and the model counted 11.2%
fewer searched positions. Both trials increased runtime.

The packed bucket stores its newest position and two distances back
from that position. The independent eight-byte key keeps longer
matches available. Considering fewer lengths cut time within the
packed-bucket variants while retaining the size pass for every
fixture. Two compiler profile trials for caching spill slots
produced byte-identical native objects and workers.
[Hash and probe model](diagnostic/sparse-forward-cost.py)
· [Packed bucket model](diagnostic/packed-recent-cost.py)
· [Build identities and compiler settings](build-pins.json)

## Replay

Replaying canonical bytecode for the smallest-output variant and
the full-length variant reproduced both native objects and workers
byte for byte. Both replayed workers independently decoded all
81 streams. The linker inputs and pinned compiler follow the
[prior forward-parser recipe](../long-parser-trials/README.md).
Silesia remains the holdout for the full speed and size gate.
[Saved profile](compiler.mcfg)

```sh
gzip -dc forward-recent-buckets.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
```

[Smallest-output source](forward-recent-buckets.mec.gz) ·
[Smallest-output bytecode](forward-recent-buckets.mecb.gz) ·
[Full-length bytecode](forward-recent-full.mecb.gz) ·
[All trial sources](trial-sources.json.gz)
