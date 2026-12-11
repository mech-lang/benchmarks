# Reusing the Level 6 match and lazy lookahead

The private diagnostic calls the frozen Mech match search and lazy lookahead. It copies the original seek miss and defer conditions from the pinned source and uses them to return a position and packed match. It accepts an aligned complete page from the live history rows and stops with 258 bytes left in the page. The read-only numeric entry uses 12,404 bytes of Cranelift code, a 192-byte frame and a two-word result. [Compiler revision](https://github.com/mech-lang/mech/commit/4c4d31e82400d2e7f1fdad66eed6ec07c05d65af) · [Build identities](bindings.json)

All 17,521,576 complete match tokens agreed with the earlier native worker across 12,906 Silesia pages. The replay traversed each page once and alternated which producer went first. Summed diagnostic time was 1.685709 s for the read-only entry and 1.391687 s for the earlier producer. These timings cover different amounts of bookkeeping and measure page preparation in isolation. [All twelve rows](read-only/silesia.tsv) · [Earlier producer](earlier-producer.clif)

The batch experiment writes the same tokens into a private bounded heap. On x-ray it agreed on all 1,636,658 complete tokens. Each fresh page retained its owned row with zero copied payload bytes and released its heap reservation. Reusing the same row descriptor across calls failed the expected backing-identity check. The batch took 98.206 ms against 74.456 ms for the earlier producer over the x-ray pages. The existing public archive still uses history-only workers. [Batch observations](owned-row/x-ray.tsv) · [Copy accounting](owned-row/x-ray.stderr) · [Owner check](owned-row/reused-owner-refusal.txt)

## Replay

Use the frozen Level 6 source, configuration and limits from the history-worker release package. Supply the private diagnostic compiler described in that release's query evidence. The build records give the exact commands used on the M1. Use fresh directories when re-emitting the objects. [Archive and query evidence](../checked-history-workers)

```sh
shasum -a 256 -c files.sha256
python3 -B read-only/build.py "$LEVEL6_SOURCE" "$NEW_DERIVED" "$QUERY_COMPILER" "$LEVEL6_CONFIG" "$LEVEL6_LIMITS"
cmp "$NEW_DERIVED/diagnostic.o" read-only/diagnostic.o
cd read-only
rustc +nightly-2026-03-03 --edition=2024 -Awarnings -O \
  -C link-arg=diagnostic.o -C link-arg=../earlier-workers.o check.rs -o "$CHECK"
"$CHECK" "$SILESIA_DIR/x-ray"
```

For the owned-row test, use the same native runtime build as the published matched archive comparison. Adjust the paths in the recorded link command for your checkout and use `../earlier-workers.o` for the earlier kernel bundle. [Owned-row check](owned-row/check.rs) · [Recorded link command](owned-row/link.command)
