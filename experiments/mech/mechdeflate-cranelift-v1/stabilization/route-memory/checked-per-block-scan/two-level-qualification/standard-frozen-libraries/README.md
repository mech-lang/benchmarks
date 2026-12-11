# Standard frozen encoder libraries

On the M1, compiler `0fc7e42d` built the frozen Level 6 static library through the standard release CLI. The package verifies against the frozen source, configuration, compile limits, CLI digest, and v9 work contract. Its archived program object is byte-identical to the selected source and bytecode replays. [Level 6 archive and verification](level6/)

The exact compressed package includes the generated header, manifest, link map and compiler report. Level 12 and the two-level package are still running through the standard replay.
