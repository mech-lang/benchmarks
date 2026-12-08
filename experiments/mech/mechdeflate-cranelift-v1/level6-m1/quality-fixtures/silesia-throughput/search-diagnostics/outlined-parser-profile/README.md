# Instruction samples of the qualified Level 6 parser

Each of the 12 Silesia files was inflated and verified before
collecting instruction samples from the native Mech worker.
The symbol-stripped copy retained identical machine text and produced
the same compressed stream. Each file contributed a two-second
sampling window. The sample shares are weighted by the per-file
elapsed times in the separate full qualification.

| Region | Share of weighted samples | Time implied by sample share |
| --- | ---: | ---: |
| Separately compiled parser | 88.57% | 2.301 s |
| Enclosing compact entry and other code | 11.43% | 0.297 s |

Fourteen of the 24 busiest parser instructions load from its stack
frame. Together these sites account for about 20% of the weighted
samples. The largest offsets include 0x2d8 and 0xb20. Samples at a
given instruction can reflect earlier work in the pipeline, so these
shares do not measure the savings from removing any instruction.

[Summary and hot instructions](summary.json) · [Per-file instruction counts](instructions.json.gz)
· [Raw samples and worker hashes](samples.tar.gz) · [Full benchmark](../scan-region-layout/README.md)
