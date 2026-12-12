# Packed skip and dense hash prefetch measurements on M1

The comparison uses the published C11 archive inputs, SHA-256 `af328169fa9ede9fa22b7942eedf2c8db297627606254c6eb2c871c417b87c85`, with the Level 12 object relinked for each diagnostic.
Each row records one timed call per actor with independently checked Deflate streams, byte counts and hashes.

| Candidate | Silesia file | Mech (ms) | libdeflate (ms) | Mech / libdeflate |
| --- | --- | ---: | ---: | ---: |
| Skip directly on the packed zero word | mr | 2269.648 | 2273.290 | 0.99840× |
| Skip directly on the packed zero word | sao | 366.304 | 384.568 | 0.95251× |
| Skip directly on the packed zero word | x-ray | 348.844 | 345.221 | 1.01049× |
| Skip directly on the packed zero word | xml | 990.613 | 1218.447 | 0.81301× |
| Skip on the packed zero word with the earlier matcher | mr | 2280.207 | 2269.629 | 1.00466× |
| Skip on the packed zero word with the earlier matcher | sao | 365.253 | 389.405 | 0.93798× |
| Skip on the packed zero word with the earlier matcher | x-ray | 347.130 | 345.127 | 1.00581× |
| Skip on the packed zero word with the earlier matcher | xml | 987.200 | 1218.955 | 0.80987× |
| Prefetch the dense hash and keep the paired store | mr | 2287.437 | 2268.979 | 1.00813× |
| Prefetch the dense hash and keep the paired store | sao | 364.478 | 385.397 | 0.94572× |
| Prefetch the dense hash and keep the paired store | x-ray | 346.511 | 344.799 | 1.00496× |
| Prefetch the dense hash and keep the paired store | xml | 990.618 | 1218.715 | 0.81284× |

Proving that zero skipped positions encode as a zero word removed the shift from the common matcher branch. The two related builds use the same source patch with different matcher profiles.
The dense hash prefetch retains the paired halfword store. It narrowed the x-ray gap in this screen and lost on mr.
All three candidates lost x-ray. The full published archive scored 81/81 in both warmed fixture traversals at each level, 12/12 on Level 6 Silesia and 11/12 on Level 12 Silesia.

[Raw measurements](timings.csv) · [Object and profile hashes](identities.json)
