# Preserved AArch64 register for the Level 6 spill

This compiler trial reserves the low half of an unused callee-saved
vector register for a private integer spill. The selected Mech function
uses ordinary Apple AArch64 calls without exception edges. Each preserves
the low half. The compiler replaces the original stack write and 18
reloads with moves involving d8. The normal prologue and epilogue save
and restore d8. The register checker accounts for the dedicated low half
after allocation. Other calling conventions retain the earlier behavior.

The compiler reproduced the qualified control object and executable
byte for byte with the option disabled. Both register tests passed,
covering 513,600 checks in the existing witness and a call-join witness
that verifies the saved halves around its entry. The callback clobbers
the upper halves. The candidate preserved all 81 fixture streams and
destination prefixes. All 12 Silesia streams independently inflated
and matched libdeflate at 67,509,984 total bytes.

The screen covered dickens, mozilla, nci, webster, and x-ray. Each
traversal used all six actor orders. The average total was
1.889310 s for the candidate, 1.884882 s for the
qualified Mech control, and 1.249794 s for libdeflate.
The candidate took 1.5117× libdeflate's time and the change against
paired Mech was +0.23%.

[Timings and pins](summary.json) · [All observations](observations.json.gz)
· [Register plan](register-plan.txt) · [Compiler patch](callee-preserved-spills.patch)
· [ABI checks](witness.log) · [Settings](settings.txt)
