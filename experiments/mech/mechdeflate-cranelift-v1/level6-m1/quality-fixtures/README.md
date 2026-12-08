# Level 6 compression quality on the 81 M1 fixtures

Each quality pass requires a byte-identical raw DEFLATE stream or a
strictly smaller stream than the pinned libdeflate Level 6 result. Each
run timed three workers over all 81 preloaded fixtures in both traversals.
Each traversal used three cycles of all six actor orders, with a warmup
before timing. Python's zlib independently inflated every stream and
checked the output prefix and source bytes.

| Build | Identical | Smaller | Total compressed bytes | Timing wins in both orders | Geometric mean time vs libdeflate |
| --- | ---: | ---: | ---: | ---: | ---: |
| libdeflate L6 | — | — | 2,555,922 | — | 1.000× |
| [Selected speed build](../silesia-holdout-7/README.md) | 25 | 7 | 2,734,190 | 81/81 | 0.204× |
| [Reference parser](reference-parser/summary.json) | 81 | 0 | 2,555,922 | 9/81 | 1.648× |
| [Reference with fast paths](specialized-parser/summary.json) | 79 | 2 | 2,555,576 | 58/81 | 0.333× |
| [Short blocks and match search](short-block-and-match-search/summary.json) | 78 | 3 | 2,555,574 | 60/81 | 0.321× |
| [Stored-span dispatch](stored-span-dispatch/summary.json) | 77 | 4 | 2,555,266 | 61/81 | 0.320× |
| [Packed Huffman symbols and match probes](huffman-and-probe-trials/summary.json) | 77 | 4 | 2,555,266 | 61/81 | 0.289× |
| [Ending-word bounds](ending-word-bounds/README.md) | 74 | 7 | 2,555,263 | 63/81 | 0.273× |
| [Precomputed medium links](precomputed-links/README.md) | 74 | 7 | 2,555,263 | 63/81 | 0.277× |
| [Sliding-window index](rolling-window-links/README.md) | 74 | 7 | 2,555,263 | 63/81 | 0.270× |
| [Predecessor branch changes](predecessor-branches/README.md) | 74 | 7 | 2,555,263 | 63/81 | 0.272× |
| [Bounded medium index](medium-index-bounds/README.md) | 74 | 7 | 2,555,263 | 63/81 | 0.271× |
| [Output and lookahead](medium-output-and-lookahead/README.md) | 74 | 7 | 2,555,263 | 64/81 | 0.271× |
| [Alphabet and sliding index](distance-and-alphabet/README.md) | 74 | 7 | 2,555,263 | 64/81 | 0.270× |
| [Indexed search phases](indexed-search-phases/README.md) | 74 | 7 | 2,555,263 | 65/81 | 0.263× |
| [Adaptive medium parser](adaptive-medium/README.md) | 74 | 7 | 2,555,263 | 65/81 | 0.249× |
| [Sliding-window scan](sliding-scan-trials/README.md) | 74 | 7 | 2,555,263 | 66/81 | 0.246× |
| [Selected quality build](large-short-match-quality/README.md) | 74 | 7 | 2,555,263 | 81/81 | 0.241× |

The selected speed build row comes from the same run as the reference
with fast paths. The first reference run recorded its own selected
speed build timings. The first fast-path candidate produced smaller outputs on
`16384-distribution-change` (11,367 vs 11,708 bytes) and
`prefix-random-1048576` (1,048,661 vs 1,048,666 bytes).

The reference uses the pinned lazy match selection and block split
rules in Mech with Cranelift. The second candidate batches literals,
derives split statistics from Huffman frequencies, and handles stored,
constant, and periodic inputs separately where applicable. The 1 MiB natural fixture took
2.595× libdeflate's time. Its CPU sample put 1,088 of 3,036 main-thread
samples in the native loop that advances to the next eligible match.
The remaining samples primarily fell in the native encoder entry.

The third candidate reuses the ending word across failed predecessor
checks and uses a small single-block history on short inputs. It also
produces 68 bytes on `128-biased-dynamic`, versus 70 for libdeflate, and
matches the same 52 bytes on `prefix-periodic-1024`. Both now win in
each timing order. The 1 MiB natural fixture took 2.116× libdeflate's
time. The 21 timing losses in that run occur on natural and mixed inputs.

The stored-span candidate uses the reference parser on a compressible
prefix, copies a verified uniform interior span into stored blocks, and
restarts the match dictionary for the suffix. On `heldout-mixed-131073`
it produced 75,341 bytes versus libdeflate's 75,649. It took 0.9157×
libdeflate's time in the forward order and 0.9203× in reverse. The other
80 streams match the short-block candidate. The 20 remaining timing
losses occur on natural text. Silesia remains reserved for a candidate
that qualifies on all 81 fixtures for size and runtime.

The focused search screens retain all size and timing results. The
cost-based parser compressed the 1 MiB natural fixture to 289,728 bytes
versus 293,564 for libdeflate. Its time was 3.363× libdeflate's. The
predecessor search experiments and compiler-setting variants recovered
no additional natural-text timing wins.
[Screen observations and build identities](natural-search-screens.json.gz)
· [Cost-based parser source](priced-matches-screen.mec)

The fixed-history, row-wrapper, tagged predecessor, and match extension
trials recovered zero natural-text wins. The tagged variants preserved all
81 incumbent streams. On the 1 MiB natural fixture the tagged table took
2.806× libdeflate's time and the incumbent took 2.114× in the same run.
[Builds and counterbalanced observations](match-table-trials/README.md)

The four-byte-only match table reproduced every stored-span stream. Its
1 MiB natural-text median improved from about 28.5 ms to 27.2 ms. Libdeflate
took about 13.5 ms. The focused trial recovered zero wins.
[Match table builds, compressed streams, and timings](four-byte-history/README.md)

An explicit one-row schema gave the four-byte parser a small additional
gain. Both row-schema builds passed all 81 size checks. The trial recovered
zero timing wins.
[Row-schema trials and CPU samples](row-geometry-trial/README.md)

Computing the byte-window origins once per predecessor search kept all
61 timing wins and all 81 size passes in a complete retest. The 1 MiB
natural input took 25.0 ms, down from 27.3 ms in the paired baseline run.
[Full retest and reproducible build](row-geometry-trial/search-window/README.md)

The shared short history lowered the paired times for the two 1 KiB
text fixtures by 12.6% and 13.6%. It retained 61 timing wins and 81
size passes in the full M1 run.
[Full short-history run and compiler fix](short-history-trials/README.md)

Frequency buckets, packing the used Huffman symbols, and specialized
match probes retained all 61 timing wins and 81 size passes. The two
1 KiB text fixtures took about 18% less time than the shared-history
build. The 1 MiB text fixture took 7.86% less time.
[Full Huffman and match-probe run](huffman-and-probe-trials/README.md)

Returning a packed match result and preferring preserved registers cut
up to 3.14% from the paired medium-text runtimes. The candidate retained
61 timing wins and all 81 size passes. A short lookahead parser saved
three bytes overall with higher short-text timings.
[Match-loop results, samples, and replay](match-loop-trials/README.md)

Compiling the complete search as a read-only native phase lowered the
paired runtime by 1.26% across the 20 losses, with 61 speed wins and
81 size passes overall. A faster five-byte short-key parser came within
one byte of the size gate on each of the two 1 KiB fixtures.
[Fixed-window and read-only phase results](fixed-window-trials/README.md)

Short match pricing reduced the two 1 KiB cases to 466 bytes each,
versus 467 for libdeflate, and lowered their paired runtimes by 9.0%
and 9.6%. The full run recorded the same 61 speed wins and 81 size
passes, with seven streams strictly smaller than libdeflate.
[Short match pricing results and replay](short-encoding-cost-trials/README.md)

The forward parser gave 62 byte-identical and 19 smaller outputs
across the 81 fixtures, totaling 8,136 fewer bytes than libdeflate.
The 1 MiB text input saved 5,063 bytes and took 2.958× libdeflate's
time. The focused trials recovered zero of the 20 timing losses.
[Forward parser results, samples, and replay](long-parser-trials/README.md)

The packed recent-position trial grew the verified size advantage
to 10,451 bytes across the 81 fixtures. It took 4.097× libdeflate
time on the 1 MiB text fixture. Testing only full match lengths
reduced that to 3.284× with all 81 size passes. The 20 timing losses
remain.
[Probe and packed dictionary comparisons](forward-probe-trials/README.md)

The packed short-block pipeline recovered both 1 KiB timing wins.
The full M1 run recorded 63 of 81 wins in both traversals and
reproduced all 81 prior Mech streams. The new wins took 0.9553×
and 0.9508× libdeflate time and each produced 466 bytes versus 467.
[Full short-pipeline results and replay](short-pipeline-trials/README.md)

The single-block parser and grouped codebook retained 63 timing wins
and all 81 size passes. The 4 KiB and 8 KiB text inputs took 13.4% and
8.4% less Mech time. A second parser produced smaller streams on both
at higher runtimes.
[Medium-block trials, profiles, and replay](medium-block-trials/README.md)

The packed predecessor search retained all 63 timing wins and 81
size passes. It reduced the 4 KiB and 8 KiB natural-text runtimes
by another 15.4% and 12.4%. The reverse planner saved 8,788 bytes
against libdeflate across the 81 cases at higher runtime.
[Packed search and reverse planning trials](packed-probe-trials/README.md)

The joined writer retained the same 63 timing wins and 81 size
passes. On four text fixtures the parse-and-tally diagnostic took
85–93% of Mech’s full runtime and 1.37–1.71× libdeflate’s full runtime.
The pending-match parser saved four additional bytes overall and
took more time on the medium text cases.
[Search trials and encoder diagnostics](search-cost-trials/README.md)

The 11 candidate-filter, refill, and distance-floor trials reproduced
all 81 incumbent streams and recovered zero timing wins. The two-byte
suffix cache cut modeled candidate reads at 8 KiB by 52% and increased
paired full encoding time by 31%.
[Candidate-filter results and replay](candidate-filter-trials/README.md)

The selected Cranelift address and branch profile reduced paired time
across the 18 losses by 2.19% in a full run. It retained all 63 timing
wins and reproduced all 81 streams. The 1 MiB text fixture dropped
from 1.727× to 1.682× libdeflate’s time.
[Native samples, full timing run, and selected profile](native-heat-trials/README.md)

The contiguous predecessor layouts, bucket cache, and independent
four- and six-byte chains recovered zero additional timing wins.
The two-chain build passed all 81 size checks and saved four bytes
across the 4 KiB and 8 KiB natural fixtures. Both cases ran slower.
[Predecessor layout trials and replay](predecessor-layout-trials/README.md)

The match-reader trials reproduced the selected worker's streams.
The checked-span compiler proof removed three comparisons from each
sliding search phase and saved 0.21% across the losses on its
experimental worker. The selected build still has 63 timing wins.
[Match-read trials and compiler proof](repeated-read-trials/README.md)

Checking the existing ending-word hash head lowered paired runtime
across the 18 losses by 3.72% in a full run. The new selected build
reproduced all 81 streams and retained all 63 timing wins. The 4 KiB
and 8 KiB natural fixtures took 1.468× and 1.620× libdeflate time.
[Ending-word bounds and replay](ending-word-bounds/README.md)

Computing the medium parser's predecessor links before parsing reduced
paired runtime by 1.48% across the 18 losses and kept all 63 timing wins.
The 4 KiB and 8 KiB natural fixtures now take 1.360× and 1.459×
libdeflate time. All 81 streams reproduced the prior build.
[Precomputed links, timing evidence, and replay](precomputed-links/README.md)

Precomputing sliding-window distances reduced paired runtime by
1.03% across the 18 losses. Checking the index length saved another
0.69% in a second paired run. Both retests preserved all 81 streams
and 63 timing wins. The latest 1 MiB text fixture took 1.567×
libdeflate time. The rolling variants used less resident memory
than the selected fixed-row writer on that input.
[Sliding-window timing, memory, and replay](rolling-window-links/README.md)

Direct predecessor checks and guarded query loads reduced paired runtime
across the 18 losses by 2.11%. The full retest retained the same 63
timing wins and reproduced all 81 streams. The 4 KiB and 8 KiB natural
fixtures took 1.217× and 1.311× libdeflate time.
[Full predecessor search results, samples, and replay](predecessor-branches/README.md)

The bounded index and earlier match-search exit reduced paired runtime
across the 18 losses by 2.24%. The full run reproduced all 81 streams
and kept the same 63 timing wins. The 4 KiB and 8 KiB natural-text
fixtures took 1.060× and 1.116× libdeflate time.
[Medium index results, samples, and replay](medium-index-bounds/README.md)

Caching match fields, grouping short literal runs, and simplifying
lookahead recovered the 4 KiB natural text fixture. The full run
recorded 64 wins in both orders and reproduced all 81 streams.
The closest of the 17 remaining losses is the 8 KiB natural text
fixture at 1.043× libdeflate time.
[Output and lookahead results, diagnostics, and replay](medium-output-and-lookahead/README.md)

The new alphabet census and predecessor index reduced paired time
across the 17 losses by 2.11%. The full run kept 64 wins in both
timing orders. The 8 KiB natural text fixture took 1.76% more time
than libdeflate forward and 1.57% less in reverse.
[Alphabet and sliding-index timings, stream checks, and replay](distance-and-alphabet/README.md)

Carrying the original read-only views through indexed match search
cut paired runtime across the 17 prior losses by 10.49%. The full run
recorded 65 timing wins in both orders and all 81 size passes. Both
builds won the 8 KiB fixture in the new run. The 1 MiB natural text
fixture dropped from 1.504× to 1.309× libdeflate time.
[Indexed search results, samples, and replay](indexed-search-phases/README.md)

Grouped index stores and cached writer fields lowered paired runtime
across the 16 prior losses in two full comparisons. Both candidates
lost the 8 KiB timing win in at least one order and reproduced all 81
streams. That round retained the build with 65 confirmed wins in
both orders. The quicker large-input candidate remains available as
canonical bytecode with the matching compiler settings.
[Candidate filters, both full runs, and replay](indexed-key-filters/README.md)

The selected adaptive parser retained all 65 wins in both orders and
reproduced all 81 fixture streams. Across the 16 remaining losses,
paired runtime fell by 24.38%. The 1 MiB natural text fixture went
from 1.310× to 1.083× libdeflate time. All 36 constructed boundary
streams matched libdeflate.
[Adaptive parser timings, regression checks, and replay](adaptive-medium/README.md)

Simplifying the match loop lowered paired time by about 3% on each
16 KiB fixture. The full run confirmed the same 65 wins in both timing
orders. Both builds produced the same bytes on all 81 fixtures.
[Match-loop timing and source replay](predecessor-work/README.md)

Correcting the fixed index's last usable input position cut paired time
by 13–14% for both 32,769-byte fixtures in the full comparison. The
candidate retained all 65 wins in both orders and all 81 size passes.
[Sampled match loop, dispatch bounds, and replay](sampled-match-trials/README.md)

Rebasing 16-bit hash heads once per window recovered the 256 KiB
natural-text fixture and kept all 65 preceding wins. The selected build
reproduced the same 81 Mech streams and was 0.37–0.82% faster than
libdeflate on the new win. [Timing results and replay](sliding-scan-trials/README.md)

The medium predecessor layout and checked word loads raised the
selected score to **81 of 81 fixtures in both orders**. Seventy-four
streams matched libdeflate byte for byte and seven were smaller.
[Timing results and replay](large-parser-throughput/README.md)

The bounded three-byte dictionary and checked indexed reads retained
all 81 timing wins in both orders. The selected build also produced
byte-identical streams on all 12 Silesia files.
[Fixture and holdout timings with replay files](large-short-match-quality/README.md)

Preparing bounded predecessor distances and searching the ready
windows brought Silesia down to 3.169 s. The candidate retained all
81 fixture wins in both timing orders and matched libdeflate byte
for byte on every Silesia file.
[Timing results and replay](silesia-throughput/window-read-only/README.md)

Keeping the read-only views fixed across the prefix and suffix walks
brought Silesia down to 2.975 s. The same worker kept the 81/81 wins
in both orders and reproduced all fixture and Silesia streams.
[Timing results and replay](silesia-throughput/window-captured-prefix/README.md)

Checking the predecessor distances before reading a query word
brought the measured Silesia total to 2.962 s. The same worker kept
all 81 fixture wins in both orders and reproduced all fixture and
Silesia streams.
[Timing results and replay](silesia-throughput/window-captured-admission/README.md)

Reading the next predecessor alongside the current candidate's suffix
brought the measured Silesia total to 2.947 s. The worker reproduced the
same fixture and Silesia streams and won all 81 fixtures in both orders.
[Timing results and replay](silesia-throughput/window-eager-suffix-link/README.md)

Candidate counts and focused screens record the time and size
changes from alternate chain walks and shorter search depths.
[Search diagnostics](silesia-throughput/search-diagnostics/README.md)

## Replay

Use the compiler, shared writer, settings, and libdeflate object
identities recorded in each run's build pins. The benchmark repository's
fixture builder and counterbalanced measurement helper are in
[fixture-parity](../fixture-parity/README.md). Give the fixture builder a
run's `level6.mec` and matching `compiler.mcfg`. The fast-path candidates also
include their canonical bytecode. Rebuilding each from bytecode
reproduced its measured native object, worker, and all 81 measured
streams byte for byte.

- [Reference source](reference-parser/level6.mec), [pins](reference-parser/build-pins.json), [all observations](reference-parser/observations.json.gz)
- [Fast-path source](specialized-parser/level6.mec), [pins](specialized-parser/build-pins.json), [all observations](specialized-parser/observations.json.gz)
- [Fast-path bytecode](specialized-parser/program.mecb.gz), [replay identity](specialized-parser/replay.json)
- [Mech CPU sample](specialized-parser/natural-1048576-level6-reference-specialized-build.sample.txt.gz), [libdeflate CPU sample](specialized-parser/natural-1048576-libdeflate.sample.txt.gz)
- [Short-block source](short-block-and-match-search/level6.mec), [pins](short-block-and-match-search/build-pins.json), [all observations](short-block-and-match-search/observations.json.gz)
- [Short-block bytecode](short-block-and-match-search/program.mecb.gz), [replay identity](short-block-and-match-search/replay.json)
- [Stored-span source](stored-span-dispatch/level6.mec), [pins](stored-span-dispatch/build-pins.json), [all observations](stored-span-dispatch/observations.json.gz)
- [Stored-span bytecode](stored-span-dispatch/program.mecb.gz), [replay identity](stored-span-dispatch/replay.json)
