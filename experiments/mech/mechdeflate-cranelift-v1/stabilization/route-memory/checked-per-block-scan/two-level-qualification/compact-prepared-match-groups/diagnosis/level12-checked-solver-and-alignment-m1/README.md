# Selected solver branch and arithmetic measurements on M1

The baseline is the published C11 archive with SHA-256 `af328169fa9ede9fa22b7942eedf2c8db297627606254c6eb2c871c417b87c85`.
The focused diagnostic link replaces its Level 12 object. Each comparison records one timed call per actor and file with exact byte counts, reference hashes and independent inflation.

| Candidate | Silesia file | Mech (ms) | libdeflate (ms) | Mech / libdeflate |
| --- | --- | ---: | ---: | ---: |
| Reuse the range proof | mr | 2272.391 | 2269.049 | 1.00147× |
| Reuse the range proof | sao | 363.976 | 385.649 | 0.94380× |
| Reuse the range proof | x-ray | 347.873 | 344.958 | 1.00845× |
| Reuse the range proof | xml | 990.640 | 1224.827 | 0.80880× |
| Reuse the range and subtraction proofs | mr | 2287.749 | 2269.058 | 1.00824× |
| Reuse the range and subtraction proofs | sao | 369.153 | 384.815 | 0.95930× |
| Reuse the range and subtraction proofs | x-ray | 352.205 | 344.987 | 1.02092× |
| Reuse the range and subtraction proofs | xml | 994.911 | 1218.336 | 0.81661× |
| Reuse both proofs with the earlier matcher | mr | 2284.551 | 2273.264 | 1.00496× |
| Reuse both proofs with the earlier matcher | sao | 368.132 | 385.391 | 0.95522× |
| Reuse both proofs with the earlier matcher | x-ray | 356.699 | 346.053 | 1.03076× |
| Reuse both proofs with the earlier matcher | xml | 987.509 | 1223.007 | 0.80744× |

The checked cache construction proves the length of each live record. The first candidate uses the proof for its source branch. The other two also use it to lower the already bounded subtraction.
All twelve streams match the release byte counts and hashes. Each of the three candidates lost on x-ray and mr.


## Function alignment

These two diagnostics use the published encoder source and the published phase profiles. Only the function alignment request differs.

| Alignment | Silesia file | Mech (ms) | libdeflate (ms) | Mech / libdeflate |
| --- | --- | ---: | ---: | ---: |
| 64 bytes | mr | 2278.137 | 2268.321 | 1.00433× |
| 64 bytes | sao | 366.720 | 384.625 | 0.95345× |
| 64 bytes | x-ray | 348.138 | 345.668 | 1.00715× |
| 64 bytes | xml | 992.549 | 1218.624 | 0.81448× |
| 32 bytes | mr | 2286.477 | 2268.872 | 1.00776× |
| 32 bytes | sao | 366.836 | 384.274 | 0.95462× |
| 32 bytes | x-ray | 348.807 | 345.429 | 1.00978× |
| 32 bytes | xml | 988.917 | 1218.437 | 0.81163× |

[Raw measurements](timings.csv) · [Object and profile hashes](identities.json)
