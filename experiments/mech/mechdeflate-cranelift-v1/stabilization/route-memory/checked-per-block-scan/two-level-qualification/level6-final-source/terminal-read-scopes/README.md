# Validate terminal read ancestry and locate the numeric phase displacement

[Compiler 1ae651ba47](https://github.com/mech-lang/mech/commit/1ae651ba4716b9098bb7e82847dbe1ee550075d5) accounts for all 691 loop obligations and 71,769 reachable actions. [Build and selection result](summary.json) · [Compiler log](stderr.gz)

The terminal indexed read passed with its exit scope bound to the enclosing visit. The standard compiler then stopped at a numeric phase store. The raw and optimized IR show how two neighboring halfword stores share their address with a two-byte displacement. All 124 checked-entry tests passed. No package was emitted.
