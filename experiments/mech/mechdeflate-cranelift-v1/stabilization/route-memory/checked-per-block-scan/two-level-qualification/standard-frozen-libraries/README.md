# Standard frozen encoder libraries

On the M1, compiler `0fc7e42d` emitted both frozen standalone libraries through the standard release CLI. Both packages verify against their frozen source, configuration, compiler limits, CLI digest and emitted v9 contracts. The program objects in the archives are byte-identical to the corresponding source and decoded replays.

| Level | Checked library | Selected code bytes | Stack bytes | Serialized work nodes |
| --- | --- | ---: | ---: | ---: |
| 6 | [Standalone package](level6/package.tar.gz) | 194,328 | 6,016 | 1,445 |
| 12 | [Standalone package](level12/package.tar.gz) | 66,836 | 11,504 | 1,216 |

The complete compressed packages include the generated headers, manifests, link maps and compiler reports. The separate combined archive is the target for the public API and performance qualification.
