# Level 6 match queries from the frozen native plan

The diagnostic emits two read-only regions from the compiler's canonical plan for the frozen Level 6 encoder. The first performs the original primary search. The second includes the original lookahead floor and lazy search. Both use the compact compiler's existing outlined-entry flow and initialization checks. The functions use typed U8 and U16 loans and have no heap or external calls. The primary body uses 9,444 bytes of code and 128 stack bytes. The lazy body uses 10,152 bytes of code and 144 stack bytes. Source and independently decoded bytecode emitted identical objects and metadata. [Typed boundaries](kernel/typed-cuts.json) · [Build identities](bindings.json) · [Selected code sizes](kernel/entry-sizes.json)

The replay matched 17,521,576 complete tokens across 12,906 pages on all 12 Silesia files. It called both sources with the current history, alternated evaluation order by page and checked every complete token against the earlier worker. The extracted queries and diagnostic token consumer took 1.941773 s summed across the pages. The earlier producer took 1.321267 s. Page preparation is measured in isolation. [All observations](silesia.tsv)

The first lazy extraction skipped the first comparison through the collection element convention. The flow check refused it for a missing live value. The replayed compiler executes the original entry action for a query. The patch is a diagnostic with pinned plan boundaries. The release archive uses the checked history workers. [Initialization refusal](kernel/entry-refusal.log) · [Compiler overlay](replay/diagnostic-compiler.patch.gz) · [Current archive](../checked-history-workers)

## Work evaluator trials

The direct branch and fixed slot trials changed the evaluation of the same validated work expression. Both diagnostics linked the same encoder objects and passed the public C11 checks. The work-denial measurements isolate time before generated compression, with medians in nanoseconds. The fixture columns show each direct one-pass win count. The trials had mixed results and the release retains its existing evaluator. [All measurements and patches](work-evaluator)

| Trial | Level | Prior miss ns | Trial miss ns | Prior hit ns | Trial hit ns | Prior fixture wins | Trial fixture wins |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| direct branch | 6 | 4292 | 5209 | 209 | 333 | 65/81 | 62/81 |
| direct branch | 12 | 917 | 1000 | 125 | 166.5 | 67/81 | 67/81 |
| fixed slots | 6 | 1167 | 1125 | 41.5 | 42 | 64/81 | 65/81 |
| fixed slots | 12 | 292 | 459 | 42 | 42 | 63/81 | 64/81 |

## Replay

Check the file hashes. Apply the diagnostic overlay only in an isolated copy of the pinned compiler checkout. The recorded compiler commands list their exact dependencies. Rebuild the probe from `replay/query.rs` and the saved compiler config reader, then emit the source and bytecode forms. Compare the regenerated object with `kernel/queries.o`. [Compiler command](replay/frontier-ready.command) · [Source command](replay/source.command)

The kernel objects can replay the token comparison directly with the pinned Rust toolchain. Set `REPLAY` to this evidence directory and supply the same unpacked Silesia files. [Earlier worker identity](../source-derived-match-replay/bindings.json)

```sh
cd "$REPLAY"
shasum -a 256 -c files.sha256
cd replay
rustc +nightly-2026-03-03 --edition=2024 -Awarnings -O \
  -C link-arg=../kernel/queries.o -C link-arg=earlier-workers.o check.rs -o "$CHECK"
"$CHECK" "$SILESIA_DIR/x-ray"
```
