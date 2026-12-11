# Verify packed-read elimination and record the selected scalar writer refusal

[Compiler 2dc80ac7b4](https://github.com/mech-lang/mech/commit/2dc80ac7b4039fee7b0cee773e10815a67cee82b) accounts for all 691 loop obligations and 71,769 reachable actions. [Build and selection result](summary.json) · [Compiler log](stderr.gz)

Selection passed the packed-read checks and stopped at the scalar append for source site 6865. The failed build emitted no package. Each removed packed read needs an explicit unreachable-block or equivalent-load witness. A matrix alternative also needs a verified removal. Live effects still have to match their original addresses, widths, guards and markers.

All 117 checked-entry tests passed. The release CLI used pack.patch. The tested commit in complete.patch adds an explicit i64 result type to one test-only instruction. Both patches are retained to identify the exact build and test sources.
