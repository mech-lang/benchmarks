# Two-level MechDeflate release candidate for Apple arm64

[Download the relocated package](mechdeflate.tar.gz) · [Manifest](manifest.json) · [Package verification](package-verification.stdout)

The static archive inside the package is `lib/libmechdeflate.a`. Its SHA-256 is `d6ec45a99bcfeaad2bd4bd4fbbab24832f030889b247ffa601071834c02f9a19`. Select level 6 or 12 when creating a context. The default is level 12.

The standard [Cranelift compiler](https://github.com/mech-lang/mech/commit/6b1217769906743dd43c2ebbf82c60fdc71fb117) built each encoder separately, then built both together twice. The second combined build supplied the relocated archive. Each retained package was read back and every file compared with the respective on-disk build. Admission inventories, selected resources and serialized work agree between builds for each level. [Object sections and relocations](object-sections.json) match for each encoder. The combined build exports Level 6 with a shorter module symbol. The verifier rejected all three tamper cases.

The separate [Huffman tree diagnostic](replay/tree.stderr.gz) reproduced the earlier refusal for a cycle without a proven visit bound. The production Level 12 encoder passes its full scope check. [Standalone source and bytecode agreement](regressions/)

| Level | Active scopes | Code bytes | Stack bytes | v9 nodes | Verification |
| --- | ---: | ---: | ---: | ---: | --- |
| 6 | 685 | 666,948 | 16,832 | 1,101 | [Details](standalone/level6/verification.json) |
| 12 | 81 | 66,836 | 11,504 | 1,219 | [Details](standalone/level12/verification.json) |

[Compiler and tree](compiler.revision) · [CLI digest](compiler.sha256) · [Toolchain](toolchain.txt) · [Build recipe](../build-and-qualify.sh) · [Level 6 inputs](../level6-final-source/verification.json)
