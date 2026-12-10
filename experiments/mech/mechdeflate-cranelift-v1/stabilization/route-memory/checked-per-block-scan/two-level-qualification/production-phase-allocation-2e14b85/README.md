# M1 phase collection selection

The standard compiler at 2e14b85f393ee35cf9d5f04d271ae2f892b8a34b accounts for the zero-filled table allocations that replace the three source collection backedges. The allocation verifier checks the exact lowered count, element width, initialization mode and owner adoption. Its phase test confirms that the initialized bytes are summed across the certified phase visits and rejects a different parent or phase count. [Focused regression](focused-test.log.gz)

The frozen Level 12 and combined builds keep all 81 source scopes and 606 source effects. Their next refusal is an additional selected CFG cycle. The scan and both reduced writers keep their preceding selected refusals. Level 6 remains at source admission. All six attempts exited 1 and emitted no encoder archive. [Replay summary](result.json) [Raw captures](capture)

The 138 maintained and owner checks and 12 regenerated v8 digests belong to the preceding compiler checkpoint. This successor has the separate focused check and standard build and replay shown here. [Preceding checkpoint](../production-packed-reads-0e2aa93)
