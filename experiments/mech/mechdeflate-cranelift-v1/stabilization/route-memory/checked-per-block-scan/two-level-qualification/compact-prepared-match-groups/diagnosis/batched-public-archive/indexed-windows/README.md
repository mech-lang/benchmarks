# Earlier reads in the Level 6 indexed seek

The current position and the earlier candidates use the same four-byte prefix width. A second proof checks that the admitted distance chain keeps each predecessor at or before the current position in the same input loan. The suffix read also checks that its offset comes from the clipped best match. [Read proof](indexed-read-proofs.patch.gz) · [Build identities](identities.json)

The variants that used direct reads in the whole predecessor walk and in its first-prefix arm passed source admission. Selected control-flow verification found an entry that bypassed the certified loop header. The narrower suffix variant kept the guarded ending load and used the proven width for the initial word of that comparison. It passed selected verification and the two-level C11 consumer. [Whole-walk receipt](both-indexed-windows-compile.txt.gz) · [First-prefix receipt](prefix-prior-window-compile.txt.gz) · [Narrower source](suffix-prior-window.patch.gz) · [Consumer](suffix-prior-window-consumer.txt)

The narrower build won 78/81 in both batched directions. The address and owner-count control won 79/81 in the same run. All 81 compressed streams matched their frozen outputs and inflated independently. [Every timed block, warmup and stream](suffix-prior-window-fixtures.json.gz)

| Natural 1 MiB input | Address and owner-count control | Narrower read | libdeflate |
| --- | ---: | ---: | ---: |
| Forward | 12.919 ms | 13.093 ms | 12.802 ms |
| Reverse | 12.926 ms | 13.093 ms | 12.818 ms |

The generated indexed seek grew from 6,400 to 7,296 bytes of instruction span. Static byte loads rose from 24 to 32 and stack accesses from 107 to 135. The wide read instruction count stayed at 14. Scheduling the existing immutable word in the same phase produced the address and owner-count object byte for byte. [Instruction counts](indexed-instructions.json) · [Scheduling configuration](scheduled-level6.mcfg) · [Scheduling receipt](scheduled-immutable-word-compile.txt.gz)
