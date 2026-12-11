# Comparing the earlier workers and the packaged library

This diagnostic compares the current Apple M1 static archive with the original Level 6 and Level 12 worker executables. It uses one correctness call per actor and case, followed by two timed calls with reversed actor order. The `x-ray` comparison uses one correctness warmup and four timed calls. Every observed compressed stream was checked against its recorded output and independently inflated. The packaged Level 6 streams match the final worker, including the seven fixtures that are smaller than libdeflate. The packaged Level 12 streams match libdeflate. [Published archive and direct timing pass](../../README.md)

| Fixture level | One call per case in the published pass | Two calls per case after warmup in this diagnostic |
| --- | ---: | ---: |
| 6 | 67/81 | 74/81 |
| 12 | 68/81 | 75/81 |

The normal package timings include checking the loans, evaluating the work allowance, setting up the accounted heap, encoding and acquiring the result. The earlier workers enter the native encoder using prepared views and their own heaps. The Level 6 worker uses a separate schedule with three producers above 1 MiB and a tuned serial encoder through 1 MiB. The checked package uses its scoped prepared matches on the large-input path. The earlier fixture runs used more observations and longer balanced warmups. [Earlier Level 6 timing and linkage](../../../../../../../level6-m1/final-parallel/README.md)

The remaining Level 6 losses in this pass include five natural or Reymont prefixes between 1 and 16 KiB, a periodic prefix, and the biased dynamic case. The early package losses on `empty` and `320-overlap` did not persist with this warmup. The current package and historical serial worker took 21.75 µs and 21.96 µs on `prefix-natural-1024`, and the current libdeflate path took 16.67 µs. The old confirmation reported about 12.8 µs for Mech and 13.5 µs for libdeflate with its original measurement protocol and environment.

Level 12 `random-1024` was 23.35 µs in the earlier worker, 39.25 µs in the archive and 34.06 µs in the current libdeflate path. Five more Level 12 cases lost in this pass. This diagnostic keeps both measurements for every fixture and all first calls. [Level 6 rows](level6.json) · [Level 12 rows](level12.json) · [All fixture measurements](fixtures.jsonl.gz)

| Level 12 `x-ray` | Mech ms | libdeflate ms |
| --- | ---: | ---: |
| Pooled earlier three-session run | 342.753 | 343.800 |
| Earlier executables in this diagnostic | 346.457 | 343.690 |
| Public archive in this diagnostic | 351.217 | 345.202 |

The four timed public calls all lost by 5.26 to 6.25 ms. The earlier worker won two of four. The same 5,747,146-byte stream was produced throughout. The earlier and current Level 12 builds share the Mech source. The biggest generated phase changes are in the cost-selection routine and its caller. The checked package retained the earlier match-finder profile and register weights for the cost phase, with a new block layout and fingerprint for the latter. [All `x-ray` observations](xray.json) · [Inputs](inputs.json)

Run [compare-historical-library.py](compare-historical-library.py) with the original and public executables, original fixture data, and the pinned Silesia corpus. The script takes the new output directory, reference directory, older Level 12 build directory, public paired driver, and older Silesia libdeflate executable, in that order. The older Level 6 worker and its linked libraries come from the reference directory.


## Compiler checks

The indexed Level 6 phase already selects an eight-byte read for its grouped loop and a four-byte read for its tail. An explicit root-level word pack with the same independent window check emitted a byte-identical object. [Selected reads](level6-index-read-selection.json)

A separate Level 12 trial moved one immutable matcher load with its selected memory check. The new read passed admission and the measured streams stayed identical. The archived schedule remained faster on `x-ray` and `sao` in this three-file diagnostic. [Load scheduling observations](level12-load-scheduling.json)
