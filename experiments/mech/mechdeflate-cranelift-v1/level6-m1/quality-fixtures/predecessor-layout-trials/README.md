# Level 6 predecessor layouts on the M1

The selected build still wins **63 of 81 fixtures** in both timing
orders and passes all 81 size checks. These four candidates recovered
zero of the 18 remaining timing losses. Each focused run compared its
candidate with the selected Mech worker and pinned libdeflate on the
18 losses and eight winning controls. All eight controls passed in
both timing orders in every run.

| Candidate | 4 KiB paired Mech time vs libdeflate, incumbent → candidate | 8 KiB paired Mech time vs libdeflate, incumbent → candidate |
| --- | ---: | ---: |
| Contiguous predecessors with a cached prefix | 1.604× → 2.568× | 1.761× → 2.587× |
| Contiguous predecessors with a compact tag | 1.582× → 2.995× | 1.775× → 2.759× |
| Cache for frequently visited buckets | 1.590× → 2.730× | 1.738× → 2.480× |
| Independent four- and six-byte chains | 1.594× → 2.776× | 1.784× → 2.497× |

Each timing traversal used separate warmups and three cycles of all six
actor orders per fixture. The records include every timing block,
absolute medians, output sizes, and stream hashes.
[Summary](summary.json) · [Raw observations and stream checks](observations.json.gz)

The two contiguous layouts and the bucket cache reproduced all 81
selected streams. They also reproduced the reference streams on 135
generated cases and passed 12 constructed collision and tail cases.
The two-chain build independently inflated all 81 fixture streams and
147 generated streams, with all destination prefixes preserved. It
produced 999 versus 1,002 libdeflate bytes on the 4 KiB natural fixture
and 2,372 versus 2,373 on the 8 KiB natural fixture. Its other 79 fixture
streams matched the selected build. Overall it produced 2,555,259
bytes across the 81 inputs, versus 2,555,922 for libdeflate, with 72
byte-identical streams and nine smaller streams. Silesia remains the
holdout.

The exact bucket model reproduces the selected medium parser's match
choices. Buckets with at least eight positions accounted for 77% and
75% of predecessor visits on the 4 KiB and 8 KiB natural fixtures.
The separate two-chain model estimated 29% and 35% fewer visits
on those inputs. The native build verified the model's compressed
sizes. Its full encode took about 75 µs and 151 µs on the two
fixtures. The paired incumbent took about 43 µs and 108 µs.
[Bucket model](diagnostic/medium-bucket-coverage.py) ·
[Two-chain model](diagnostic/longer-key-chain.py)

CPU samples on the actively encoding workers put 48% and 45% of the
two-chain build's main-thread samples in its largest numeric phase on
the 4 KiB and 8 KiB text fixtures. The same phase accounted for 27%
and 31% in the paired incumbent.
[CPU sample counts](summary.json) · [Raw profiles](observations.json.gz)

## Replay

Build the canonical two-chain bytecode with the saved compiler profile
and link it with the same fixture host and allocator objects. The
replay matched the measured native object, linked worker, and all
81 decoded fixture stream records byte for byte.
[Build identities](build-pins.json) ·
[Linker recipe](../medium-block-trials/README.md)

```sh
gzip -dc medium-dual-prefix.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
```

[Canonical bytecode](medium-dual-prefix.mecb.gz) ·
[Saved compiler profile](compiler.mcfg) ·
[All trial source fragments](trial-sources.json.gz)
