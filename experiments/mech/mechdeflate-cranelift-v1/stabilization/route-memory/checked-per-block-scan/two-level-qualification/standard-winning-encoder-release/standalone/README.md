# Standalone Apple arm64 encoders

Both clean CLI builds exited zero on [compiler 6b12177699](https://github.com/mech-lang/mech/commit/6b1217769906743dd43c2ebbf82c60fdc71fb117). The package verifier read each archive, checked the compiled object against its manifest, and verified the source, configuration, limits, complete certificate, selected resources and v9 work record. Each stored package was unpacked in memory and compared file by file with its build.

| Level | Source loops | Active scopes | Memory operations | Helper calls | v9 nodes | Download |
|---|---:|---:|---:|---:|---:|---|
| [6](level6/verification.json) | 691 | 685 | 10,405 | 2,529 | 1,101 | [Package](level6/package.tar.gz) |
| [12](level12/verification.json) | 81 | 81 | 1,131 | 359 | 1,219 | [Package](level12/package.tar.gz) |

[CLI digest](../compiler.sha256) · [Input and prefix boundaries for Level 6](level6/work.json) · [Level 12](level12/work.json) · [Work calculation check](../../level6-final-source/work-offsets/compare-work.py)
