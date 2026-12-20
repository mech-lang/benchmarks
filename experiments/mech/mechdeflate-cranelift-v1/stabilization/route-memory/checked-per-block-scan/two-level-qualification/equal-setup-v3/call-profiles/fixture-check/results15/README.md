# Level 6 vector reduction, M1 fixture check

| Build | Level 6 reuse | Level 6 fresh | Level 12 reuse | Level 12 fresh |
|---|---:|---:|---:|---:|
| Default 12 | 49/81 | 58/81 | 3/81 | 7/81 |
| Tuned 12 | 69/81 | 80/81 | 76/81 | 81/81 |
| check15 | 71/81 | 80/81 | 76/81 | 81/81 |

The [configuration change](../BUILD-15.md) affected only the Level 6 object. All other archive inputs have identical hashes. The [disassembly](../check15/helper.txt) shows two widening vector multiplies. The [earlier sample](../../medium-samples/README.md) put the simple dot product at 12.71% of the 128-byte call and 5.62% of the periodic 1,024-byte call.

## Both profiled loops and all changes in pass status

Times in ns per call. Change is check15 Mech minus tuned 12 Mech.

| Level 6 case | Policy | Tuned 12 | check15 | Change | C in check15 | Outcome |
|---|---|---:|---:|---:|---:|---|
| 128-biased-dynamic | reuse | 6770.1 | 5978.3 | −791.8 | 5390.8 | still behind |
| 128-biased-dynamic | fresh | 7265.7 | 6501.5 | −764.2 | 9064.6 | still ahead |
| prefix-periodic-1024 | reuse | 7644.5 | 7274.2 | −370.3 | 7514.8 | gained |
| prefix-periodic-1024 | fresh | 8211.0 | 7676.8 | −534.3 | 11222.5 | still ahead |
| heldout-window-32767 | reuse | 357249.5 | 366958.0 | +9708.5 | 363917.0 | lost |
| heldout-window-32767 | fresh | 361729.0 | 369354.0 | +7625.0 | 367083.5 | lost |
| prefix-natural-4096 | reuse | 24973.2 | 24619.0 | −354.2 | 24690.4 | gained |
| prefix-natural-8192 | reuse | 55541.7 | 53993.2 | −1548.5 | 56298.5 | gained |
| prefix-natural-8192 | fresh | 60798.7 | 58270.7 | −2528.0 | 62007.0 | gained |

Measured gains in the two targeted cases were 11.7% and 4.8% with reuse. The sampled natural text cases use other loops, so the three text wins alone give little evidence about the vector reduction. The 32,767-byte loss needs investigation. Mech was slower on 110 of 324 fixture comparisons and C was slower on 142. [All elapsed and process CPU changes](all.csv) include each regression, thread counts, both policies and the four alternating-length controls. The [transcript](../check15/m1/raw.txt) replayed to an identical ledger. Both peer output checks passed throughout.

[Totals](totals.csv) cover 129,480 calls per policy and peer. With reuse, Mech took 5.340 s elapsed and 5.349 s process CPU. Fresh took 5.372 s and 5.379 s. The maximum was four threads at Level 6 and one at Level 12. C was single threaded. See the [machine, compiler and linkage pin](../check15/pin.json) and [C checks](../check15/checks). The two reference builds are the matching subset of [the previous full qualification](../../../history-workers/comparison-12/README.md). This check did not measure Silesia.

Reproduce the comparison from the parent directory with `python3 -B compare.py NEW check15`.
