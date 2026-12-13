# Direct M1 comparison for the four-record MechDeflate archive

The normal two-level C11 archive emitted the exact Level 12 object from the matched four-record screen. The published compiler base is `ba803c40e019ea5288678c3e44e193d784ee5e2e`. The source patch records the candidate changes. The manifest and archive digest identify the exact built package.

| Level | Silesia wins | Mech total s | libdeflate total s | Mech / libdeflate | x-ray Mech / libdeflate ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 6 | 12/12 | 1.445869 | 1.876784 | 0.770397× | 66.825 / 79.296 |
| 12 | 12/12 | 27.905859 | 33.517923 | 0.832565× | 344.288 / 345.035 |

Each direct row measures one call per actor. All 186 Mech streams matched the frozen references and inflated independently. The separate warmed fixture qualification remained pending at publication.

[Level 6 rows](level6-direct.json.gz) · [Level 12 rows](level12-direct.json.gz) · [Summary](summary.json) · [Manifest](manifest.json) · [Source patch](source.patch.gz)
