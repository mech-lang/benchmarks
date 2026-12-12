# Folding fresh owner counts in Level 6

The saved Level 6 compiler setting folds 42 reference-count loads after proving their fresh backing owners. The candidate is a checked object linked ahead of the current two-level archive through the same public C11 entry. The C11 consumer passed work and backing checks. Each timing also matched the frozen stream and independently inflated. [Compiler setting](level6.mcfg) · [Compile receipt](compile.txt) · [Consumer](consumer.txt) · [Identities](identities.json)

Each case had a warmup and two timed calls with balanced actor and implementation order. Fixture wins went from 73/81 to 76/81 in this comparison. Silesia stayed at 12/12. The totals were 28.978 ms and 28.815 ms on the fixtures and 1.440324 s and 1.445498 s on Silesia. [All observations](observations.json.gz) · [Replay](../outlined-reads-and-short-calls/compare.py)

The natural 1 KiB fixture improved from 24.145 to 20.229 µs, against 15.459 µs for libdeflate. The same input under the Reymont fixture label improved from 27.041 to 25.729 µs, against 20.000 µs. The natural 4 KiB and held-out window 32,768 cases lost with the candidate. [Current published library](../short-input-cache/package)
