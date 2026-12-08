# On-demand fingerprints in four-predecessor packets

The exact C census recorded 305,560,222 suffix visits. A different
fifth byte excluded 123,660,298 candidates, or 40.47%. A four-bit
fingerprint excluded 118,275,528. Of 60,158,612 full packets,
33,299,456 were within 2,047 bytes of their record owner. Four-bit
fingerprints could exclude all four positions in 6,595,663 of
those dense packets.

The relative version stores four distances from the packet's owner
and leaves the head table in epoch positions. The cached variant
reuses space in each dense record for four eleven-bit distances
and four fingerprints. The suffix walk charges the original budget
for every skipped position and visits every possible match in
the original order. The instrumented cache built 17,603,428 packed
records and skipped 6,609,495 whole packets. The mask model checked
20,000 position records and all 65,536 four-lane inputs.

Every native C comparison produced the pinned libdeflate stream on
all 81 fixtures and 12 Silesia files. Independent inflation and
destination-prefix verification passed. Each screen timed dickens,
mozilla, mr, nci, and webster in all six actor orders per traversal.

| C build | Candidate | Paired control | libdeflate | Change vs control |
| --- | ---: | ---: | ---: | ---: |
| Relative positions | 1.239979 s | 1.101233 s | 1.270259 s | +12.60% |
| Cached fingerprints | 1.560467 s | 1.240775 s | 1.270672 s | +25.77% |

The first comparison used the original four-position packets as its
control. The second used the relative packets. These timings describe
the C diagnostic.

[Paired timings and pins](summary.json) · [Raw blocks and exact-stream checks](observations.json.gz)
· [Reference census](packet-census.json) · [Cache census](cache-counts.json) · [Build inputs](sources.tar.gz)

## Separate cache with the original absolute positions

The separate cache kept the original packet layout and learned
four-bit tags on the second encounter. All 81 fixture streams and
12 Silesia streams matched pinned libdeflate after independent
inflation and destination-prefix verification. The matched
five-file run took 1.348212 s, compared with 1.101529 s for the
original four-position worker and 1.269999 s for libdeflate.
The cache took 22.39% longer than the paired worker.

[Timings and identities](absolute-summary.json) · [Raw blocks and checks](absolute-observations.json.gz)
· [Source and rebuild inputs](absolute-sources.tar.gz)
