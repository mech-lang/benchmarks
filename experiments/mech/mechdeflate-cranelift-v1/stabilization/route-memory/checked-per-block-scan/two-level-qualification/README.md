# Two-level production qualification

Both the ported Level 6 encoder and the pinned Level 12 encoder passed standalone and combined checked emission on Apple arm64. The [relocated package](standard-winning-encoder-release/mechdeflate.tar.gz) contains one static library with Level 12 as the default. [Compiler, manifests, package checks and archive identity](standard-winning-encoder-release/) · [Standalone libraries](standard-winning-encoder-release/standalone/) · [Production C11 and public smoke results](standard-winning-encoder-release/public-checks/)

The earlier [two-level Apple arm64 package](standard-bounded-block-release/mechdeflate.tar.gz) contains one static library with Levels 6 and 12. Its relocated archive SHA-256 is `4983f48fc434e622ce49696fecb381b09564ec7fdf662ba3c9d5b9d81555aab4`. [Build and integrity checks](standard-bounded-block-release/)

The C11 consumer and Level 12 smoke passed. The Level 6 smoke failed the required XML digest. All 93 Level 6 archive streams match the earlier parser. The winning serial parent and parallel worker both reproduce all 93 required streams. The replacement must carry the later implementation through checked emission before timing. [Public checks and stream identities](standard-bounded-block-release/public-checks/)

Compiler `8423c35f` proves a minimum advance for each nonterminal Level 12 block. All 93 frozen input and prefix lengths now fit the checked work arithmetic. The earlier standalone Level 12 contract overflowed on nine Silesia cases. Both frozen programs passed source and decoded replay. [Block bounds, object bytes and 186 checks](verified-block-visits-v9/) · [Standard build and 181 retained checks](standard-bounded-block-release/)

The three reduced packages passed the relocated C11 checks. All 12 sealed v8 digests matched. [Reduced scan](standard-reduced-scan-c11/) · [Reduced writers](standard-reduced-writers-c11/) · [Sealed v8 compatibility](standard-linked-and-sealed-v8/)

## Earlier qualification work

Compiler `0fc7e42d` emits checked v9 objects for both frozen encoders. Source and decoded bytecode produce identical objects and complete selected resource certificates. Both frozen standalone libraries passed the standard CLI package checks. [Standalone archives](standard-frozen-libraries/) · [Local regression checks](standard-frozen-regressions/) [Frozen objects and 185 checks](selected-frozen-encoders-v9/) · [Source and bytecode agreement](selected-frozen-forms-v9/)

An earlier standard M1 replay consumes the Level 6 tree, length-count, width-assignment and canonical-code certificates. Level 6 reaches packed-header run encoding. Level 12 discharges the scan entry premises and reaches whole-entry work and ownership. The replay includes both reduced drivers, the relocated alphabet receipt and the refreshed regressions. [Latest tree and scan replay](tree-scan-slice-110d084/)

The starting standard M1 CLI exercised both frozen encoder sources and the combined release command. The production archive is still pending checked admission. The public Level 6 campaign also requires a real fixture and Silesia smoke run before the full schedule. [Starting checkpoint and actor controls](tools/)

The Level 6 compiler proves three alphabet visits with two backedges. The two initialized rows have 288, 32 and 19 U32 entries in their respective visits, for 678 emitted entries, 684 filter evaluations and six collection terminal visits. The assembler still uses the frozen encoder and saved configuration. The outside C11 witness distinguishes all three visits by returning byte 3 for nonempty input and byte 0 for empty input. [Witness consumer](alphabet-consumer.c) · [Relocated archive digest, report and link map](alphabet-witness/)

The frozen build also consumes the active-symbol gather and gap-sort certificates. The frequency starts are 0, 288 and 0, and each phase has its own bound on the number of used symbols and their ten-bit ordinals. The literal-only branch can bypass gathering. The remaining Level 6 tree merge must carry the private row and bound both queue selectors and the current output slot. The reduced driver reuses the production Huffman helpers and reproduces the tree-loop refusal. [Reduced driver](huffman_tree_frontier.mec) · [First clean production replay](first-production-replay/)

The frozen Level 12 build traces the guarded cache read through unchanged pairs, the short append, and multiple appends through the returning search loop. The short and long writes both fit the clipped match length and the header replacement returns in cache lane 1. The runtime tests cover the five advances from position 7 to 12, with counts 4, 3, 2, 1 and 0, as well as a reconstructed reuse and a rewound block endpoint. [Frozen source witnesses](https://github.com/mech-lang/mech/blob/c29d5a03e4840381cc76aaa5fb2b149a82961cf7/hosts/gpu/tests/fixtures/native/deflate-block-scan-witness.mec)

In the final standard executable, reconstructed reuse fits the low 32 bits. The offset is at most 32,767 and the extension at most 258. The compiler proves the nonzero transition on edge `2158 → 2481` under the current-position and incoming-count premises. It establishes a count at most 257, and the zero case produces the whole word zero. The open Level 12 gate is the entry and ordinary continuation proof, including the physical cache bounds. [Final M1 reports and compiler digest](production-replay/) · [Source and decoded results](regressions/encoded-reuse-check.json)

The source allocates `min(1500513, 257 * min(input_length, 6000))` cache entries on the production path. The physical proof must cover that actual allocation as well as the 1,500,000 ordinary continuation threshold and the separate path that bypasses it during a positive skip. The reset and rewind paths carry the scanned cursor separately from the block endpoint.

The final compiler passed 18 focused tests, the 50 retained regressions, the new phase-cost regression, the limits snapshot and the repository boundary audit. All 12 fresh v8 digests matched the sealed reference. The archive-bound public Level 6 control rejected an altered link-map digest. [Final regression logs](regressions/) · [Control negative check](tools/archive-binding-negative.log)

From this qualification directory, replay the individual builds and the combined build against a standard release executable from the clean compiler checkout. Pass `alphabet-witness` to reproduce the standalone tree refusal and C11 phase run.

    bash replay-frontiers.sh /path/to/mech /path/to/release/mech /path/to/new-results alphabet-witness

## Tree and scan starting checkpoint

`tree-scan-start/` records the fresh M1 replay of compiler `52fa386`. The
relocated alphabet witness returned 0 for empty input and 3 for nonempty
input. The reduced tree refused edge `409 → 408`, the frozen Level 6 encoder
refused `1921 → 1920`, and both the frozen Level 12 encoder and combined
command surfaced `476 → 475`.

Run the asserted starting checkpoint using that compiler checkout and CLI.

    bash replay-frontiers.sh /path/to/mech /path/to/release/mech /path/to/new-results checkpoint-52fa386

The assertion compares terminal refusals, the lowered Tail fingerprint, and
consumed certificates with the sealed reports. It also checks the relocated
C11 receipt and rejects an altered commit, tree, or refusal for an unrelated
reason. The default replay retains its diagnostic capture behavior.
