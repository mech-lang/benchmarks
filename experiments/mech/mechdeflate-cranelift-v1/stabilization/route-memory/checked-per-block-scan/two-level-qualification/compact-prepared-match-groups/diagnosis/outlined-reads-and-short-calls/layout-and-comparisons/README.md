# Level 12 code layout and match comparisons

Both screens used the public C11 driver and the M1 comparison method from the [outlining screen](../README.md). Each candidate kept the frozen streams and the pinned libdeflate comparator. The table includes every fixture and the x-ray median for each side. Times are in milliseconds.

| Candidate | Archive fixture wins | Candidate fixture wins | Archive Mech / libdeflate on x-ray | Candidate Mech / libdeflate on x-ray |
| --- | ---: | ---: | ---: | ---: |
| Matching root tail profile | 70/81 | 72/81 | 351.102 / 345.541 | 351.687 / 345.271 |
| Reused match comparisons | 74/81 | 61/81 | 350.929 / 347.128 | 351.805 / 345.307 |

The historical root profile recorded 47,328 bytes. The production root emits 51,072 bytes, so the compiler skips that profile. The [matching profile](root-tail-profile.json) restores its historical end offset modulo 128. It added 112 bytes after the selected machine body. X-ray was 0.585 ms slower in the candidate.

The [comparison probe](probe-comparisons.py) pins the archive object by digest. In two runs of adjacent comparisons, it reuses flags or a known result on the original fallthrough. Other incoming branches perform their original operations in the existing alignment padding. The change applies to the diagnostic object only. X-ray was 0.876 ms slower, and the fixture count fell by 13. The emitted object identities and edited instructions are recorded alongside the observations. Run the probe with the archived Level 12 object and a new output directory as its two arguments.

The source experiment extended the existing stable price-model check to short blocks. The changed lowering failed selected indexed read verification, so it produced no measured object.

- [Root tail observations](root-tail.json.gz)
- [Comparison observations](reused-comparisons.json.gz)
- [Diagnostic object identities](identities.json)
- [Comparison probe instruction identities](comparison-object.json)
- [Short price-model admission](short-model-admission.txt)
