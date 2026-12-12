# Reusing distance arithmetic and bit fields in checked MechDeflate

The paired C11 driver alternated implementation and actor order. Each case used a recorded warmup and two timed calls. X-ray used four timed calls. Every stream matched the frozen reference and inflated independently. [Previous two-level archive](../short-hash-and-single-use-placement/package) · [Level 6 observations](level6-distance-price.json.gz) · [Level 12 observations](level12-tally-extract.json.gz) · [Object and driver identities](identities.json)

| Level | Suite | Control wins | Diagnostic wins | Control Mech / libdeflate ms | Diagnostic Mech / libdeflate ms |
|---|---|---:|---:|---:|---:|
| 6 | Fixtures | 75/81 | 76/81 | 28.446 / 48.304 | 28.388 / 48.242 |
| 6 | Silesia | 12/12 | 12/12 | 1,437.278 / 1,876.385 | 1,437.073 / 1,873.964 |
| 12 | Fixtures | 74/81 | 75/81 | 349.099 / 486.928 | 348.782 / 488.110 |
| 12 | Silesia | 3/3 | 3/3 | 2,938.795 / 2,994.492 | 2,933.179 / 2,992.169 |

The Level 6 trial computes the distance minus one directly from the current and prior ordinals. The checked proof recognizes the equivalent wrapping inverse-distance expression and retains the existing predecessor and length checks. Natural-1024 improved from 22.833 to 20.209 µs and still took 1.3091× the libdeflate time. The C11 consumer passed the exact backing boundary and the new work boundary. [Source and proof](level6-distance-price.patch.gz) · [C11 consumer](level6-consumer.txt)

The Level 12 diagnostic replaced two redundant unsigned bit-field extractions inside the literal tally with no-ops. The two links placed that function at the same address. Comparison and conditional branch instructions preserve the source and result registers on both applicable edges. Each replaced instruction has one predecessor. The x-ray median fell from 343.955 to 342.819 ms, compared with 344.762 ms for libdeflate. Each matched pair saved 0.537–1.411 ms. The Silesia rows here cover x-ray, mr and sao. [Instruction verification and replay](replay-nop.py) · [Receipt](instruction-receipt.json) · [C11 consumer](level12-consumer.txt)

The separate Level 6 first-word reuse reached an unresolved checked traversal at backedge 108 → 107. It emitted no encoder object. [Admission receipt](level6-prefix-reuse-admission.json)

A narrower first-word trial preserved the repeated-input loop. Checked admission reached machine emission, where the selected packed read lost its current length guard. [Admission receipt](level6-first-word-admission.txt)

The ordinary compiler emits the exact faster Level 12 object using the same register and branch checks. Code size and offsets stay fixed. The repeated extract is reused only when it has one predecessor and the comparison and branch preserve both registers. The standard archive was built with this compiler. [Mech source](https://github.com/mech-lang/mech/commit/e5af6d972bcc86617b9d7e051cc94ed09297abc7) · [Packaged archive and results](package)

A separate Level 6 diagnostic exercised the same instruction pattern in the larger closed entry. It replaced 55 proven repeats and retained the original layout. Its fixture count went from 77/81 to 77/81 and its Silesia count went from 12/12 to 12/12. This experiment used an inspected object and has its own timings. [All observations](level6-root-extract.json.gz) · [Instruction receipt](level6-root-instruction-receipt.json) · [Replay](level6-root-replay-root-fields.py)
