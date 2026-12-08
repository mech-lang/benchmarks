# Level 6 full matches in the initial and lazy searches

Both admitted eight-byte probes now send a zero difference directly to
match extension. A nonzero difference still checks the shorter prefix
before continuing. The change preserves the window bounds, ordered
predecessor visits, and match selection. The native search witness passed
1,440 cases, and the linked worker passed independent inflation and
destination-prefix verification on all 93 streams.

The writer and the combined executable, including the proven contiguous
short-input reads, replayed byte for byte.

## Balanced four-file screen

The screen used xml, reymont, webster, and dickens. Webster's paired time
against libdeflate was 0.99460× forward and 0.99739× reverse. The candidate
was faster than paired Mech in all four files in both directions. The
sums of the file medians improved from 0.668765 s to 0.666300 s forward and
from 0.669734 s to 0.666225 s reverse.

## Full M1 comparison

| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 2.114224 s | 2.119440 s | 1.930816 s | 81/81 | 4/12 |
| Reverse | 2.055921 s | 2.071901 s | 1.874037 s | 81/81 | 3/12 |
| Pooled | 2.085072 s | 2.095671 s | 1.902427 s | 81/81 in both | 3/12 in both |

The pooled time saved 10.60 ms against paired Mech. The best qualified
absolute time remains 2.070723 s. The seven smaller and 74 identical
fixture streams were preserved. All 12 Silesia streams matched
libdeflate at 67,509,984 bytes.

The absolute file times average the two traversal medians. The directional
scores use the geometric mean of the six paired block ratios.

| File | Mech | Paired Mech | libdeflate | Mech / libdeflate forward | Mech / libdeflate reverse |
| --- | ---: | ---: | ---: | ---: | ---: |
| xml | 28.282 ms | 28.414 ms | 29.184 ms | 0.97073× | 0.96707× |
| reymont | 80.562 ms | 81.905 ms | 81.394 ms | 0.99792× | 0.98714× |
| dickens | 149.063 ms | 149.472 ms | 151.523 ms | 0.67460× | 0.99869× |
| webster | 416.594 ms | 420.888 ms | 416.185 ms | 0.99967× | 1.00153× |

Two forward dickens blocks took 638.655 ms and 586.186 ms on libdeflate.
Those blocks were much longer than the other four and drove the published
forward margin. All actor-order blocks are included in the paired score
and the saved observations. The reverse margin was 0.13%.

[Full scores and medians](summary.json) · [All timing blocks and stream checks](observations.json.gz) ·
[Search and writer replay](replay-writer.py) · [Writer inputs](writer-inputs.tar.gz) ·
[Short-input replay](replay.py) · [Short-input inputs](native-inputs.tar.gz) ·
[Verified object and worker hashes](replay-hashes.json) · [Previous full comparison](../short-window-contiguous/README.md)
