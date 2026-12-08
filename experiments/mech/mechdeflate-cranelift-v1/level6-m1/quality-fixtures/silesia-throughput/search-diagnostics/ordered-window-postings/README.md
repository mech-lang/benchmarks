# Level 6 contiguous match lists and packed guard on Apple M1

The C diagnostic groups the positions of each four-byte hash in
contiguous lists. Each list keeps the reference candidate order
across the current and preceding 32 KiB pages. The suffix variant
uses the visit budget to find the oldest allowed prefix position
directly. If the suffix lists contain at most eight entries, it
checks their complete eligible range. Both outputs reproduce the
pinned libdeflate stream on every fixture and Silesia file.
[Builder](build-c.py) · [Index source](hc-postings.h.in) · [Verification](verify-c.py)

Gathering the lists from local chains or splitting them into
radix groups gave the same bytes. The diagnostic timed page
preparation inside the encoder. The table sums the per-file
means of two calls measured in the instrumented workers.
[Builders](layouts.py) · [Profiling driver](profile-builders.py)

| List builder | Encoder time | Page preparation | Other time |
| --- | ---: | ---: | ---: |
| Count and scatter | 2.297609 s | 0.748825 s | 1.548784 s |
| Compact prior chains | 2.698431 s | 1.133834 s | 1.564597 s |
| Split into radix groups | 2.807443 s | 1.252213 s | 1.555229 s |

The Mech variants keep the original index. The live distance
and visit budget occupy separate fields in one word.
Testing their two marker bits stops the walk once either limit
is exceeded. Both variants passed the model's 100,525 cases.
They reproduced all 81 qualified fixture streams and all
12 pinned Silesia streams, including independent inflation
and destination-prefix verification.
[Mech builder](build-guard.py) · [Guard model](check-guard.py) · [Model output](guard-model.log)

## Timing screen

The paired screens covered dickens, mozilla, nci, webster,
and x-ray. Both traversals use all six actor orders. Times
average the sums of per-file medians.

| Candidate | Candidate | Paired worker | libdeflate | Candidate / libdeflate | Change vs. paired worker |
| --- | ---: | ---: | ---: | ---: | ---: |
| C contiguous lists | 1.536285 s | 1.092588 s | 1.248023 s | 1.2310× | +40.61% |
| C contiguous lists with suffix ranges | 1.669653 s | 1.092160 s | 1.248857 s | 1.3369× | +52.88% |
| Mech packed guard with decreasing state | 2.125804 s | 1.894228 s | 1.250215 s | 1.7004× | +12.23% |
| Mech packed guard with increasing state | 2.121342 s | 1.893736 s | 1.249424 s | 1.6979× | +12.02% |

[Timings and build pins](summary.json) · [All timing and correctness records](observations.json.gz) ·
[Mech source and canonical artifacts](mech-source.tar.gz) · [Qualified Mech results](../../window-suffix-monotone/README.md)
