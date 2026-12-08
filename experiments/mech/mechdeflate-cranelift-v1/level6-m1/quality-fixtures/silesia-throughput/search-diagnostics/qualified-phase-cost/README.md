# Level 6 M1 qualified profile

The sampled parser reproduced all 12 qualified streams. Its parser and refill bytes match the frozen build, with all 28,174 non-relocation parser instructions checked. Each file's shares are scaled to its qualified compression time. Estimates are in milliseconds.

| File | Match walks | Initial scan and probe entry | Lookahead probe entry | Seek exit ownership | History refill | Identified writer blocks | Other instructions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| dickens | 59.6 | 7.7 | 2.1 | 5.0 | 9.3 | 12.0 | 29.0 |
| mozilla | 122.3 | 62.9 | 14.8 | 13.1 | 60.5 | 51.8 | 132.1 |
| mr | 47.5 | 8.3 | 2.6 | 1.6 | 8.3 | 10.2 | 27.7 |
| nci | 56.8 | 7.3 | 1.1 | 2.8 | 25.5 | 11.0 | 31.5 |
| ooffice | 18.7 | 12.2 | 2.4 | 2.8 | 5.6 | 10.9 | 18.8 |
| osdb | 21.6 | 10.2 | 1.2 | 2.1 | 10.5 | 8.3 | 16.9 |
| reymont | 37.5 | 2.8 | 1.2 | 2.2 | 4.6 | 6.0 | 17.1 |
| samba | 49.0 | 15.6 | 1.8 | 4.5 | 19.1 | 16.0 | 39.1 |
| sao | 28.9 | 19.8 | 2.5 | 2.5 | 6.4 | 11.9 | 20.5 |
| webster | 144.9 | 28.3 | 3.2 | 20.4 | 34.6 | 42.2 | 93.9 |
| x-ray | 14.5 | 22.9 | 5.7 | 2.1 | 8.4 | 18.1 | 31.2 |
| xml | 9.4 | 1.7 | 0.3 | 0.9 | 4.3 | 2.2 | 6.6 |
| **Total** | **610.7** | **199.6** | **39.0** | **60.0** | **197.2** | **200.5** | **464.4** |

The writer row covers only identified output blocks. Other instructions include unassigned parser blocks and separately outlined runtime helpers.

[Sample records and tooling](sample-inputs.tar.gz) · [Instruction attribution](profile.json.gz) · [Profile and binary hashes](summary.json)
