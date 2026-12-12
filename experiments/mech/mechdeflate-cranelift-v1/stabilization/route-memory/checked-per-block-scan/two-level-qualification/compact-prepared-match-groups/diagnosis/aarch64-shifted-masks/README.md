# AArch64 shifted low masks on Apple M1

The trial fuses a contiguous low mask and a left shift into `ubfiz`. Both checked objects use the frozen encoder sources. The link map bound both candidate objects to the C11 consumer and comparison driver. The consumer retained the exact work and backing boundaries. Every measured stream matched its frozen bytes and inflated independently. [Compiler change](placement.patch.gz) · [Encoding checks](field-encodings.txt) · [Identities](identities.json) · [Public consumer](c11-consumer.txt)

The saved Level 12 matcher register profile rejected the first emission. The cost and matcher control flows retained all 294 and 1,055 register blocks. The matcher’s old native profile used a 5,112-byte literal offset. The final-emission rule relocated it to 5,120 bytes and removed one uniquely identified old head. The new matcher mapped 320 of 321 native block entries, and the cost solver reused its saved layout. The checked emitter accepted both updated profiles. [Initial refusal](original-matcher-profile-refusal.txt) · [Matcher layout recovery](matcher-layout-mapping.json) · [Cost layout](cost-layout-mapping.json) · [Profiles](profiles)

## Paired C11 comparison

The existing runner alternated link and implementation order. It used two timed calls per fixture after one correctness warmup and four timed calls for x-ray. The Level 12 Silesia portion covered x-ray. [Level 6 samples](level6.json.gz) · [Level 12 samples](level12.json.gz) · [Published archive](../aarch64-bitfield-extract/package)

| Level | Scope | Archive wins | Candidate wins | Archive Mech / libdeflate ms | Candidate Mech / libdeflate ms |
| --- | --- | ---: | ---: | ---: | ---: |
| 6 | Fixtures | 73/81 | 75/81 | 28.490 / 48.239 | 28.374 / 48.333 |
| 6 | Silesia | 12/12 | 12/12 | 1,439.249 / 1,879.165 | 1,438.651 / 1,875.617 |
| 12 | Fixtures | 76/81 | 76/81 | 350.078 / 486.657 | 346.425 / 486.588 |
| 12 | x-ray | 1/1 | 0/1 | 344.856 / 345.306 | 345.347 / 345.051 |

Level 6 recovered the 1 MiB natural prefix and the held-out 32 KiB window fixture by paired median. Level 12 x-ray lost all four timed candidate pairs and finished 0.296 ms behind libdeflate by median. The package rollout enables placement in the Level 6 preset. [All paired observations](level12.json.gz) · [Standard archive and direct comparison](package)

Apply the diagnostic patch to the recorded compiler revision, bind the configurations to the shipped and supplemental profiles, and use the usual checked emitter. The standalone Level 6 module stem is `mechdeflate_l6`. The saved replay scripts capture the register-block checks and the unique native layout recovery. [Configuration](configs) · [Replay](replay)
