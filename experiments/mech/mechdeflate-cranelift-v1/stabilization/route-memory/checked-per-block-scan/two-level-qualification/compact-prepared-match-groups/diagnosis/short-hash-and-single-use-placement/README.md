# Checked short hashes and single-use bit-field placement

Level 6 now extracts the three-byte hash's 12-bit field in one instruction. Each bank index stays within its original 4,096 slots. Level 12 fuses a mask and shift only when the masked value has one use. The matcher retained its register-weight control flow, and the block layout was transferred to the checked machine-code entries. [Mech source](https://github.com/mech-lang/mech/commit/aed822ef23b8609032c833900de65ac52e942752) · [Previous archive](../aarch64-shifted-masks/package) · [Checks](checks)

The paired C11 driver used the pinned libdeflate and verified every frozen output by digest and independent inflation. Each case had one recorded warmup and two timed calls per actor. X-ray had four timed calls per comparison. Actor and implementation orders alternated. Counts use the timed medians, and the times sum those medians. [Level 6 fixtures](level6-fixtures.json.gz) · [Level 12 fixtures and x-ray](level12-fixtures.json.gz) · [Level 6 Silesia](level6-silesia.json.gz) · [Level 12 Silesia](level12-silesia.json.gz) · [Actor identities](identities.json)

| Level | Suite | Previous wins | Candidate wins | Previous Mech / libdeflate ms | Candidate Mech / libdeflate ms |
|---|---|---:|---:|---:|---:|
| 6 | Fixtures | 73/81 | 78/81 | 28.625 / 48.197 | 28.522 / 48.408 |
| 6 | Silesia | 12/12 | 12/12 | 1,438.216 / 1,875.176 | 1,443.781 / 1,882.446 |
| 12 | Fixtures | 75/81 | 77/81 | 350.731 / 488.969 | 349.587 / 488.466 |
| 12 | Silesia | 12/12 | 12/12 | 27,951.202 / 33,532.376 | 27,964.833 / 33,522.841 |

The Level 12 candidate won 8/8 timed x-ray calls against libdeflate, with leads of 1.904–3.162 ms. The first fixture calls remained at 65/81 for Level 6 and 68/81 for Level 12 in these screens. [Standard archive and direct result](package)
