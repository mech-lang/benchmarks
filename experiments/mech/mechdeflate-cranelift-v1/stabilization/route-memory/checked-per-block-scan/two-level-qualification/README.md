# Two-level production qualification

Hold integration through #1002. The standard M1 CLI has exercised both frozen encoder sources and the combined release command. The production archive is still pending checked admission. The public Level 6 campaign also requires a real fixture and Silesia smoke run before the full schedule. [Starting checkpoint and actor controls](tools/)

The Level 6 compiler proves three alphabet visits with two backedges. The two initialized rows have 288, 32 and 19 U32 entries in their respective visits, for 678 emitted entries, 684 filter evaluations and six collection terminal visits. The assembler still uses the frozen encoder and saved configuration. The outside C11 witness distinguishes all three visits by returning byte 3 for nonempty input and byte 0 for empty input. [Witness consumer](alphabet-consumer.c)

The frozen build also consumes the active-symbol gather and gap-sort certificates. The frequency starts are 0, 288 and 0, and each phase has its own bound on the number of used symbols and their ten-bit ordinals. The literal-only branch can bypass gathering. The remaining Level 6 tree merge must carry the private row and bound both queue selectors and the current output slot. The reduced driver reuses the production Huffman helpers and reproduces the tree-loop refusal. [Reduced driver](huffman_tree_frontier.mec) · [First clean production replay](first-production-replay/)

The frozen Level 12 build traces the guarded cache read through unchanged pairs, the short append, and multiple appends through the returning search loop. The short and long writes both fit the clipped match length and the header replacement returns in cache lane 1. The runtime tests cover the five advances from position 7 to 12, with counts 4, 3, 2, 1 and 0, as well as a reconstructed reuse and a rewound block endpoint. [Frozen source witnesses](https://github.com/mech-lang/mech/blob/c29d5a03e4840381cc76aaa5fb2b149a82961cf7/hosts/gpu/tests/fixtures/native/deflate-block-scan-witness.mec)

The source allocates `min(1500513, 257 * min(input_length, 6000))` cache entries on the production path. The physical proof must cover that actual allocation as well as the 1,500,000 ordinary continuation threshold and the separate path that bypasses it during a positive skip. The reset and rewind paths carry the scanned cursor separately from the block endpoint.

From this qualification directory, replay the individual builds and the combined build against a standard release executable from the clean compiler checkout. Pass `alphabet-witness` to reproduce the standalone tree refusal and C11 phase run.

    bash replay-frontiers.sh /path/to/mech /path/to/release/mech /path/to/new-results alphabet-witness
