# Late state dispatch in the Level 6 compact entry

The qualified canonical program and saved Cranelift profile were reused.
The existing loop-edge proof was tried late in code generation.
A second option considered edges with three constant state values and
selected a set with independent destinations. Both passes accepted
zero edges on the qualified program and rebuilt the same binary.

Folding literal arguments first removed 1,880 parameters. The late pass
then threaded two edges and selected four comparisons. Folding the
literals alone produced the same native object and linked worker as the
combined pass.

| Four-file screen | Mech seconds | Paired incumbent seconds | Elapsed change |
| --- | ---: | ---: | ---: |
| Folded literal arguments | 1.066572 | 1.060735 | +0.55% |

The screen covered `mr`, `sao`, `x-ray`, and `webster` with all six
actor orders in both traversals. The time is the average of the
forward and reverse sums of per-file medians. The worker reproduced
all 81 fixture streams and all four screened Silesia streams.
Independent inflation and destination-prefix checks passed.

A three-state read witness returned identical results across 140
successful cases and 120 input bounds failures. The late pass accepted
zero edges in that witness.

[Per-file timings](summary.json) ·
[Raw timings, build identities and correctness checks](observations.json.gz) ·
[Compiler patch](thread-state-dispatch.patch) · [Emission driver](emit-variants.py) ·
[Read witness](witness.mec) · [Witness checks](check-witness.py)
