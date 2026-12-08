# Level 6 native match search on the M1

The selected Cranelift profile (`hot-addresses-and-flags`) took **2.19%
less time across the 18 timing losses** by geometric mean in the full
comparison. Both workers won the same **63 of 81 fixtures** in both
timing orders. All 81 selected streams matched the incumbent,
independently inflated to the inputs and preserved the destination
prefixes. Seventy-four were byte-identical to libdeflate and seven
were smaller. Mech emitted 2,555,263 bytes and libdeflate emitted
2,555,922 bytes. Silesia remains the holdout.

| Natural text fixture | Prior Mech time, forward / reverse | Selected Mech time, forward / reverse | libdeflate time, forward / reverse | Selected time over libdeflate |
| --- | ---: | ---: | ---: | ---: |
| 4 KiB | 43.23 / 43.63 µs | 42.66 / 42.85 µs | 26.63 / 26.75 µs | 1.604× |
| 8 KiB | 110.49 / 110.28 µs | 107.36 / 107.57 µs | 60.43 / 59.92 µs | 1.780× |
| 32 KiB | 676.52 / 674.95 µs | 660.89 / 660.75 µs | 350.92 / 354.94 µs | 1.873× |
| 1 MiB | 22.45 / 22.40 ms | 21.87 / 21.83 ms | 12.95 / 13.08 ms | 1.682× |

The full comparison ran three cycles of all six actor orders with
separate warmups in each fixture traversal. Each focused trial used
the same timing method on the 18 losses and eight winning controls.
[Timing summary](summary.json) · [Raw blocks and verification](observations.json.gz)

## Native samples and focused trials

On the 1 MiB fixture, the two match-search phases accounted for 934
of the prior worker’s 1,536 main-thread samples. The selected profile
normalizes indexed addresses and simplifies conditional code generation.
The larger of those two phases has 77 ordinary compare instructions in
its emitted body, down from 85. These are static instruction counts.
[Samples, sampled disassembly and instruction counts](observations.json.gz)

Nine variants matched all 81 streams. Each also matched the reference
streams on 135 generated inputs and passed 57 sliding-window checks.
Changing the address profile alone reduced the paired geometric runtime
across the losses by 1.27%. The independent branch profile reduced it by
0.90%. Applying both produced the selected profile. The late branch
refinement produced a paired runtime within 0.05% of that build across
the losses. The two-predecessor pipeline and the direct checked-read
variant increased paired runtime on the 1 MiB fixture.
[Focused results](summary.json) · [Compiler profiles](build-pins.json) · [Source variants](trial-sources.json.gz)

The presence-filter model checked whole remaining chains for an absent
prefix and reproduced the reference’s match choices on the eight inputs
in the medium parser’s size range. For the 4 KiB and 8 KiB text cases,
the lowest modeled visit counts were 3,691 and 9,424, versus 3,840 and
10,413 for the reference. The model counts search visits and excludes
the time to maintain and consult the filter.
[Presence-filter model](diagnostic/grouped-search-cost.py)

## Replay

The selected profile is the new timing baseline. The canonical bytecode
is shared with the prior build. Replaying the bytecode with the selected
profile produced the same native object, the same linked worker and the
same 81 independently inflated streams.
[Compiler and worker identities](build-pins.json) · [Linker recipe](../medium-block-trials/README.md)

```sh
gzip -dc program.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
```

[Canonical bytecode](program.mecb.gz) · [Selected compiler profile](compiler.mcfg) · [Prior compiler profile](baseline-compiler.mcfg)
