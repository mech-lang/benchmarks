# Local cleanup of the checked Level 6 match search

The new compiler reproduced the previous eight-register control object byte for byte. The isolated search originally had 736 bytes of code and a 96-byte frame per instance. Rerunning the existing CFG cleanup locally removed the per-candidate state-tag comparisons. The separate edge-threading pass selected zero edges. Using the default leaf register preference reduced the frame to 48 bytes. The inlined worker has neither checked-phase symbol in the linked executable. The table records the size of each helper before linking and inlining.

All variants passed independent inflation and destination-prefix checks on 81 fixtures. The 16 checked-region compiler tests include both continuation outcomes, failure status and origin, and optimized inlining. The matched screen covered mr, sao, webster, and x-ray. It used all six actor orders in each traversal. Each candidate reproduced the qualified Mech and libdeflate streams.

| Candidate | Code bytes | Frame bytes | Candidate / libdeflate | Time change vs. paired Mech |
| --- | ---: | ---: | ---: | ---: |
| Caller registers for the leaf | 680 | 48 | 1.5487× | +1.87% |
| Local CFG cleanup | 556 | 96 | 1.5167× | -0.10% |
| Local cleanup and caller registers | 512 | 48 | 1.5169× | -0.20% |
| Local cleanup and inlining | 556 | 96 | 1.5064× | -0.89% |

[Raw observations, compiler settings, tests, and captures](observations.json.gz) · [Compiler patch](phase-loop-cleanup.patch) · [Emission recipe](emit-variants.py) · [Caller cleanup controls](../direct-phase-abi/README.md)
