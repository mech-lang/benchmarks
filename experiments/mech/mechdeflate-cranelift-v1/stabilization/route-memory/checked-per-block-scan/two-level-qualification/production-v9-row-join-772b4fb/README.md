# Checked v9 row concatenation on M1

The standard Cranelift release CLI emitted a static library from the ordinary two-row fixture. The package was relocated before the C11 link. The consumer confirmed the two borrowed rows produce a fresh concatenation, with no change to the loans. It exercised successful replacement with the prior result as prefix, denial preserving the prior result, same-context retry, and release after context destruction.

| Item | Observed |
|---|---|
| Source build | Exit 0 |
| Contract format and policy | 9 |
| Selected native code and stack | 624 and 304 bytes |
| Selected ledger | Two variable-length copies, four helper operations, 26 memory operations |
| Exact work for 96 input bytes and three prefix bytes | 17,506 units |
| Minimum live backing for that call | 1,219 bytes |
| Relocated archive SHA-256 | `b1b8beb360ffd4b5731e68ac26d51c09bd37d61108e3cbf98ff616403adbed9d` |
| Outside C11 result | Passed |

The package compiler snapshot is recorded in `compiler.revision`. The published compiler commit is `772b4fb24159ae41f914011ec25bea5497c8e255`. Its only difference from the package compiler snapshot is a type annotation in a test closure. The published tree passed 32 checked-entry and 28 invocation tests. The row concatenation test runs the ordinary checked object emitter on original and independently decoded bytecode and asserts identical format, work, code and stack results. The library CLI takes Mech source. Its bytecode-input refusal is retained in `decoded-cli.stderr.gz`.

The verifier checked the actual archive and C11 binary, the package manifest, the raw report and the link map. Both negative checks passed. The archive and consumer remain in the M1 runner's retained results directory recorded by the hash receipts.

To reproduce source emission from the published commit, use the standard build and the existing minimal compiler configuration at `../entry-composition/compiler.mcfg` relative to the qualification recipe. Run `replay.sh <Mech checkout> <standard CLI> <fresh results> <minimal compiler config>` and then `verify.py <results> --negative`. The original and decoded assertions are in the checked-entry unit suite.

This is the v9 row-join witness. Reduced encoder admission, the frozen two-level archive and performance qualification remain open.
