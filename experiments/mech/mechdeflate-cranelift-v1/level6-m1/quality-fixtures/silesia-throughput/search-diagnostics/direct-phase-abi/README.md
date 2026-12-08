# Direct checked-phase arguments and caller-owned cleanup on Apple M1

Both compiled search regions originally captured 16 values. The capture dump and its CFG showed that eight were used only on routes returning an error. The compiler kept ownership cleanup in the caller on a separate continuation, preserving its original branch, status and origin. The remaining eight input values and the normal and resume results fit in registers. Each native search body was 736 bytes.

Both isolated compilers passed 16 checked-region tests. The witness includes normal and resume results, failure origins, direct stack arguments, and dispatch into caller cleanup. The copied unit-test build excluded one unrelated compute-provider test whose API is absent from the cached engine. Both control objects reproduced their frozen binaries.

All workers reproduced the 81 fixture streams and destination prefixes. The timing screen covered mr, sao, webster, and x-ray. Each traversal used all six actor orders, and independent inflation recovered each file. Candidate, incumbent and pinned libdeflate wrote identical streams. The ratios divide the average traversal total by libdeflate's time in that run.

| Candidate | Candidate / libdeflate | Paired Mech / libdeflate | Change vs. paired Mech |
| --- | ---: | ---: | ---: |
| Direct arguments | 1.5723× | 1.5181× | +3.56% |
| Register results on both exits | 1.5888× | 1.5161× | +4.79% |
| Direct arguments and register results | 1.5778× | 1.5183× | +3.92% |
| Wider region with one cleanup exit | 1.6061× | 1.5182× | +5.79% |
| Eight register inputs with caller cleanup | 1.5533× | 1.5223× | +2.04% |

[Raw observations, settings, and tests](observations.json.gz) · [Direct ABI compiler patch](direct-phase-abi.patch) · [Caller cleanup compiler patch](deferred-phase-cleanup.patch) · [Qualified run](../../window-suffix-monotone/README.md)
