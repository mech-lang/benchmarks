# Level 6 suffix helper inlining inside the compact entry

The existing Cranelift inliner was enabled for the unobserved compact
entry when a private-helper allowlist was present. At each of the two
suffix search sites it inlined the plain and contiguous-view bodies.
Object relocations confirm the removal of all four calls. Compiling the
original tagged source with the same settings reproduced the qualified
object and executable byte for byte.

| Suffix loop | Mech seconds | Paired incumbent seconds | Elapsed change |
| --- | ---: | ---: | ---: |
| Grouped reads | 0.426387 | 0.396483 | +7.54% |
| Separate guarded reads | 0.447923 | 0.396469 | +12.98% |

The screen used `dickens`, `x-ray`, and `xml`. It independently inflated
the streams, verified the destination prefixes, and timed all six
actor orders in each traversal. The table averages the forward and
reverse sums of per-file medians. All three screened files matched
libdeflate byte for byte. Both builds also reproduced the qualified
worker's 81 fixture streams in independent correctness checks.

[Paired timings and object sizes](summary.json) · [Raw timings, stream verification, and relocation checks](observations.json.gz) ·
[Compiler change](inline-unobserved-root.patch) · [Native emission commands](emit-variants.py) ·
[Suffix source and preceding compiler patch](../flat-suffix-helper/README.md)
