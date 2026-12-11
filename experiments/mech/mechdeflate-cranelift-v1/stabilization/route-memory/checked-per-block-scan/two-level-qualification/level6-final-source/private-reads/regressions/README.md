# Retained compiler checks

The [release compiler](https://github.com/mech-lang/mech/commit/af4e669a457788716dae1af9a9843b2f1ab7c9ba) passed 182 tests. The 44 selected-work tests are a subset of that total. The 12 sealed v8 digests match. The v8 verifier caught all three corruptions.

The harness began on 3a5f9f35 with the graph reuse and private read changes applied. Its recorded revision identifies that base. The exact compiler source diff was checked against the published commit before sealing. The CLI and its build catalog are in the [parent receipt](../).

The literal regression uses the original 21,059-block Level 6 fixture from 8423c35fd261fd67157560c7c912685d2fcb5c0c and the reduced literal writer. Both positive cases and all five local mutations passed in source and independently decoded forms. The production request uses the current Level 6 source separately.
