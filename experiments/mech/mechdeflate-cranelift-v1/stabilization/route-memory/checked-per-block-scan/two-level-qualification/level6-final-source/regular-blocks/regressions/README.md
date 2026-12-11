# Retained compiler checks

The [regular-block compiler](https://github.com/mech-lang/mech/commit/f858fd197de32fc6fdfaf2473b94efbbdc26bf2e) passed 181 tests. The 44 selected-work tests are a subset of that total. The 12 sealed v8 digests match. The v8 verifier caught all three corruptions.

The harness began on the preceding commit with the regular-block patch applied. Its recorded revision identifies that base. The exact compiler source diff was checked against the published commit before sealing. The CLI and its build catalog are in the [parent receipt](../).

The literal regression uses the original 21,059-block Level 6 fixture from 8423c35fd261fd67157560c7c912685d2fcb5c0c and the reduced literal writer. Both positive cases and all five local mutations passed in source and independently decoded forms. The production request uses the current Level 6 source separately.
