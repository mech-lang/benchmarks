# M1 packed reads and publication retirement

The standard compiler at 0e2aa93eb97d09560d0f06385d009254b2e30c38 completed in 6 minutes 45 seconds after the M1 interruption. The build matched all 12 sealed v8 digests and passed 133 maintained checks plus five owner-count checks. The six published compiler commits each have a review request. [Build and replay results](result.json) [Local tests](regressions) [Compiler review requests](compiler-reviews.txt)

The stored and literal writers passed final output retention and retirement. Their next selected instructions are earlier owner loads. The reduced scan still refuses the selected packed read window. The frozen Level 12 and combined attempts retain all 81 source scopes and 606 source effects. Their selected root is missing backedges for source collections 38, 39 and 45. The frozen Level 6 attempt stops at source admission. All six attempts exited 1 and emitted no encoder archive. [Raw build captures](capture)

The restored Level 6 and Level 12 reference data each verified 81 fixture and 12 Silesia streams. The Level 12 preflight additionally matched the archived worker identities and session schedule. There are no new timing observations. [Level 6 receipt](level6-reference.json) [Level 12 receipt](level12-reference.json)
