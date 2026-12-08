# Level 6 compiler proof for the combined distance guard

The earlier [combined guard](../combined-distance-limit/README.md)
selected the smaller distance limit through a two-arm join. The
compiler did not carry the selected limit back to both operands.
The new unsigned proof recognizes a minimum in a comparison and
selection or a join fed by opposing unsigned branch arms. It only
uses facts from successful dominating edges when eliminating a check.

All 11 focused checks passed. They cover minimum selection, alternative
join entries, signed comparisons, maximum selection, and the previous
non-wrapping subtraction proof. The patched compiler reproduced the
[incumbent](../../window-suffix-monotone/README.md) native object byte
for byte. It proved 865 unsigned checks on the merged source, up from
863 on that source with the previous compiler.

| Worker | Mean corpus time |
| --- | ---: |
| Combined distance guard with the new proof | 2.862 s |
| Paired incumbent | 2.836 s |
| Pinned libdeflate | 1.875 s |

The merged guard with the proof preserved all 12 Silesia streams byte for
byte. Each traversal used all six actor orders. The original worker
remains the qualified result.

[Per-file timings and hashes](summary.json) ·
[All timing blocks and stream checks](observations.json.gz) ·
[Compiler patch](minimum-guard.patch) · [Focused tests](check-guards.rs.in) ·
[Test output](check-guards.log) · [Compiler settings](compiler.mcfg)
