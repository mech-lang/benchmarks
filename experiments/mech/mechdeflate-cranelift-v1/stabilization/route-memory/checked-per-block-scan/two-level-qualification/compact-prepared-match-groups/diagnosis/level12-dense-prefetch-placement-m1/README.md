# Dense prefetch placement on M1

The two Level 12 diagnostic links use the published C11 entry and pinned libdeflate. Each Silesia row times one call per actor and verifies the exact stream by independent inflation.

| Build | Silesia file | Mech (ms) | libdeflate (ms) | Mech / libdeflate |
| --- | --- | ---: | ---: | ---: |
| Dense prefetch at 64-byte alignment | mr | 2280.548 | 2273.242 | 1.00321× |
| Dense prefetch at 64-byte alignment | sao | 364.753 | 385.123 | 0.94711× |
| Dense prefetch at 64-byte alignment | x-ray | 347.301 | 345.232 | 1.00599× |
| Dense prefetch at 64-byte alignment | xml | 995.548 | 1218.541 | 0.81700× |
| Dense prefetch with the earlier matcher | mr | 2281.005 | 2276.412 | 1.00202× |
| Dense prefetch with the earlier matcher | sao | 363.763 | 385.145 | 0.94448× |
| Dense prefetch with the earlier matcher | x-ray | 344.924 | 345.205 | 0.99918× |
| Dense prefetch with the earlier matcher | xml | 1023.269 | 1241.181 | 0.82443× |

## Focused fixture traversals

Nine warmed fixtures were timed in both directions using balanced actor slots. The published archive won seven forward comparisons, and the candidate won eight. Both won all nine reverse comparisons.
The common forward miss was `prefix-random-16384`. The paired ratios were 1.01603× for the published archive and 1.00518× for the earlier matcher. Their reverse ratios were 0.94802× and 0.97280×. The published archive also lost `16384-distribution-change` forward at 1.00021×.

[Silesia timings](timings.csv) · [Fixture summary](fixture-summary.json.gz) · [Object and profile hashes](identities.json)
