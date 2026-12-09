# Literal token terminal and initialized prefix

Replay from the compiler checkout containing the literal terminal and earlier writer proofs, using `target/release/deps` from the standard M1 build.

```sh
python3 -B replay-literal-terminal.py <compiler-checkout> <standard-build-release-deps> <fresh-results>
```

The replay compares source and independently decoded plans for frozen Level 6 and the literal-quad witness. Four negative cases retain the quad proof while rejecting the terminal, including stale prefix and stale final return. A fifth retains the terminal proof while rejecting an outer result that discards the compressed row.

The empty token row makes the token loop terminal-only. It reads symbol 256 from the current codebook and resumes the quad's current row. The optional eight-byte accumulator append and the final checked flush contribute at most 16 initialized bytes, and the flush's exact row becomes the token result.

All three frozen literal writer arms start from the same prefix and feed the same outer carry. Let `P₀` be the borrowed prefix length, `K` one block's length, `N` the public input length, and `B = 1 + floor(max(N − 1, 0) / 4096)`. Stored growth is at most `K + 6`. Fixed and dynamic growth include a header of at most 8 or 575 bytes, `8 × ceil(K / 4)` payload bytes, and up to 16 terminal bytes. The prefix over the literal traversal is therefore at most `P₀ + 2N + 597B`.

The bound applies to the literal traversal. Selected copy work, physical ownership and top-level publication still require validation, and the separate match-block traversal still needs its own source extent.
