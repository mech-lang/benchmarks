# Level 6 bounded suffix proof on Apple M1

A longer match must appear in both the prefix and the suffix buckets
at the same backward distance. The new check can end a search when
the suffix bucket is exhausted and none of the remaining candidates
has the required prefix. The C diagnostic uses a complete packet with
up to three live suffix positions. On Silesia the census identifies
124,001,814 of 305,560,222 visits
(40.58%) covered by the proof. The census keeps the original
visits and reproduces the pinned libdeflate stream on every file.
[Counter and stream checks](count-visits.py) · [Comparator builder](build-comparator.py)

The Mech variants use the prepared window index. The three-visit
variants stop with a proof only when their suffix walk exhausts the
window. The explicit one-visit variant reads the candidate prefix only
after proving there is one live suffix position. The direct acceptance
variant can use this sole candidate when its span from the first
prefix candidate is within the original visit budget. The packed
variant stores the first two distances together. It uses the
same Cranelift vector-rebase compiler as its paired control.
The model checks 135,822 searches, including 71 cases where a sole
candidate was the exact winner.
[Mech builder](build-mech.py) · [Model and output](check-model.py) · [Model log](model.log)

The native workers reproduced all 81 incumbent fixture streams and all
12 pinned Silesia streams. Independent inflation and destination-prefix
checks passed for every stream. The C comparators reproduced the pinned
libdeflate streams on both suites.
[Fixture and Silesia verification](observations.json.gz)

## Timing screens

All screens covered dickens, mozilla, webster, and x-ray, with six
actor orders per traversal. The entries average the forward and
reverse sums of per-file medians. During the selective Mech screen
a concurrent compiler process reached 669% CPU. The forward
libdeflate median on mozilla was 734.3 ms, compared with
464.7 ms in the preceding screen. The timings therefore
include observations under changing CPU load. Qualification requires
the complete fixture and Silesia timing suites.

| Candidate | Candidate time | Paired worker | libdeflate | Candidate / libdeflate | Time change |
| --- | ---: | ---: | ---: | ---: | ---: |
| Mech up to three suffix occurrences | 1.798719 s | 1.679258 s | 1.115743 s | 1.6121× | +7.11% |
| Mech up to three distant suffix occurrences | 2.434541 s | 2.387949 s | 1.378995 s | 1.7654× | +1.95% |
| Mech single live suffix | 1.711480 s | 1.687217 s | 1.122913 s | 1.5241× | +1.44% |
| Mech single live suffix with direct acceptance | 1.887451 s | 1.867818 s | 1.249482 s | 1.5106× | +1.05% |
| Mech two suffix distances in one index entry | 2.024743 s | 1.678944 s | 1.100652 s | 1.8396× | +20.60% |
| C sparse suffix packet | 1.037170 s | 0.992134 s | 1.136255 s | 0.9128× | +4.54% |
| C sparse suffix packet behind a dense prefix | 1.005633 s | 0.971814 s | 1.115457 s | 0.9015× | +3.48% |

[All timing blocks and raw evidence](observations.json.gz) · [Timings and pins](summary.json) ·
[Native source, settings, and canonical artifacts](mech-source.tar.gz) ·
[Qualified Mech results](../../window-suffix-monotone/README.md)
