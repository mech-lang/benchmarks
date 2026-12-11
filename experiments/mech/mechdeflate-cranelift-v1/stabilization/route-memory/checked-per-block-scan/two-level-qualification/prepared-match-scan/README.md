# Binding the prepared Level 6 scan to sliding history

The checked compiler ties the full prepared scan to the same byte loan, epoch fills and predecessor chains it certifies for the public entry. It requires exact literal, match and observation updates. The source and decoded bytecode produced the same scan proof, selected resource facts and Level 6 object. Changing a deferred literal to add two observations removed the scan proof. The Level 12 object matched the current archive. [Compiler commit](https://github.com/mech-lang/mech/commit/69bf26ff60d1acd294ce2c5c137b4515cafd79fb) · [Selected proofs and hashes](selected-scan.json)

The diagnostic applies complete match groups without walking their token boundaries again. A group that crosses the live phase or token limit still uses the bounded subrange calculation. The read-only Mech producer reuses the same prepared match and lookahead functions with preallocated worker token storage. Its grouped pass took 1.910671 s against 1.895298 s for libdeflate, or 1.0081× its time. It won 6/12. Each output matched the frozen stream by hash and inflated independently. [Original group comparison](whole-group-observations.json) · [Read-only comparison](read-only-observations.json) · [Build identities](bindings.json)

| Silesia file | Whole group ms | Read-only producer ms | libdeflate ms |
| --- | ---: | ---: | ---: |
| dickens | 101.467 | 97.947 | 141.842 |
| mozilla | 507.383 | 503.401 | 467.786 |
| mr | 101.232 | 99.345 | 100.033 |
| nci | 246.650 | 246.358 | 150.222 |
| ooffice | 63.918 | 63.075 | 72.262 |
| osdb | 79.811 | 79.191 | 78.973 |
| reymont | 61.280 | 60.363 | 81.191 |
| samba | 209.948 | 209.010 | 163.072 |
| sao | 81.269 | 80.400 | 112.973 |
| webster | 348.574 | 346.431 | 419.159 |
| x-ray | 88.707 | 87.861 | 78.618 |
| xml | 37.454 | 37.289 | 29.169 |
| Total | 1927.692 | 1910.671 | 1895.298 |

Each case ran once per actor in each driver. The first driver alternated by case. The libdeflate column comes from the read-only driver. Each driver also recorded its own serial Mech and peer calls. The grouped timings include the worker scope, allocations, compression and joins. [All observations](read-only-observations.json)

The checked public archive still calls the serial match scan with prepared history fills. The group diagnostic uses the frozen source and the previously emitted read-only Cranelift kernel. The saved commands identify the object and runtime inputs for replay. [Public archive and timings](../checked-append-span-admission) · [Read-only kernel](../source-derived-match-replay/read-only) · [Link command](read-only/link.command)
