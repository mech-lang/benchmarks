# Checking the consumer of prepared Level 6 windows

The [consumer](windows/read.rs) transfers the former parser hooks into borrowed operations. An [independent scalar replay](serial.rs) follows the frozen Mech source for history insertion, predecessor search, lookahead, token packing and frequency updates. The three producers come from the [preceding scheduler transfer](../checked-window-producers/README.md). This check covers the transfer in isolation. The [released library](../checked-prefix-masks/README.md) has no parallel consumer yet.

## Results

The [driver](consume.rs) checks all 12 pinned files. It intentionally takes the serial fill for page numbers congruent to 7 modulo 13, then resumes the prepared path. The other pages wait for generation availability in the test only. Distinct mutable borrows enforce disjoint destination rows. The release code will also need compiler proof of live row ownership and equivalent source operations.

| Checked action | Count |
| --- | ---: |
| Prepared fills with both complete rows compared | 11,912 |
| Serial fills inside the prepared range | 994 |
| Primary answers compared | 40,245,525 |
| Lazy answers compared | 14,135,154 |
| Literal positions covered by disjoint runs | 19,757,769 |
| Complete packets checked | 2,016,852 |
| Match tokens checked | 16,134,611 |
| Input bytes covered by packets in this replay | 190,662,710 |

The scalar replay seeds both initial heads with 32,768 in bucket zero, leaves the first long link at zero and begins ordinary insertion at position one. The [earlier replay](https://github.com/mech-lang/benchmarks/commit/bc32ccec0dd0a8cd8162a9c64b5d9e126fbd8845) initialized the first position with the ordinary hash. Both gave identical query and packet results after the two warmup banks. The [seeded rows](seeded.log) also check the untouched part of each live destination against the actual initial state.

Each accepted packet produced identical positions, tokens, observations and all 320 counters. The driver also tests equality with the split boundary, insufficient history, different floors, an invalid block start, insufficient capacity, the token limit and observation overflow before admitting a packet. It compares additional query floors at regular intervals. These are semantic checks. The number of packets a real invocation can take depends on the live cursor, split points, backing and worker availability.

[Per-file results](both-queries.log) follow the order of the totals in [totals.json](totals.json). The [initial comparison](decisions.log) included overlapping suffixes in its fourth column. The final driver counts each span once, independently fills skipped pages and checks both query kinds and additional floors. All other counts agree.

## Replay

Run the [producer replay](../checked-window-producers/replay.sh) first. Set PRODUCER_OUTPUT to its fresh output directory, CORE_DEPS to the matching release dependencies directory and SILESIA to the pinned corpus. Supply absolute paths. Use nightly-2026-03-03 on arm64 macOS.

```sh
bash replay.sh "$PRODUCER_OUTPUT" "$CORE_DEPS" "$SILESIA" "$FRESH_OUTPUT"
```
