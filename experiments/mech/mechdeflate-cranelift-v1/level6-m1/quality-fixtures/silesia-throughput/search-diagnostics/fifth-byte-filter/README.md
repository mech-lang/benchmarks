# Level 6 M1 fifth-byte history filter

The refill retains an eight-bit fifth-byte tag mask for the current and previous epochs in each long hash head. An absent tag proves that a prefix cannot extend through the fifth byte. Each four-position group writes its absence bits in one byte. The prototype adds 128 KiB of head metadata and 16 KiB of output flags.

The emitted refill preserved the original three- and four-byte history links on 344,064 aligned positions. The witness checked exact prefix presence across epoch boundaries. A second check compared every rejected probe with the original bounded search on six prepared windows per file.

Each refill timing uses twelve 16 KiB ranges in both actor orders. These are isolated refill timings.

| File | Control (ns/position) | With filter (ns/position) | Sampled visits | Visits avoided |
| --- | ---: | ---: | ---: | ---: |
| mr | 1.389 | 2.279 | 172,273 | 6,274 (3.64%) |
| x-ray | 1.478 | 1.851 | 6,205 | 1,520 (24.50%) |
| mozilla | 1.389 | 1.775 | 97,118 | 2,626 (2.70%) |
| webster | 1.362 | 1.667 | 96,001 | 3,644 (3.80%) |
| ooffice | 1.417 | 1.776 | 42,230 | 3,183 (7.54%) |

Re-emitting the saved Cranelift IR with the pinned driver reproduced the measured kernel byte for byte.

[Every timing block and correctness count](results.json) · [IR](filter.clif) · [Driver and binary hashes](build-pins.json) · [Prototype](prototype.py)

[Full encoder search trials](../predecessor-loads/README.md)
