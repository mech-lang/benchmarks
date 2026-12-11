# Shorter prepared match groups in the two-level library

The Level 6 worker samples across the page and uses the recent minimum match length when it is one higher than the sample's estimate. The reader holds a published slot until it leaves that page and still checks the exact live floor. Four-match groups shorten adjustment at phase boundaries. Tally updates apply in one pass and roll back if a later tally cannot fit. [Compiler commit](https://github.com/mech-lang/mech/commit/f1074d988db56e5a23c5e3a47ae6677b835f093f)

The standard Apple Silicon archive contains both levels. The relocated C11 consumer passed and all 186 Mech streams matched their frozen outputs and inflated independently. Both checked encoder objects have the same checksums as the previous package. Concurrent calls and the 8 MiB fallback preserved their frozen streams. [Archive](mechdeflate.tar.gz) · [Manifest](manifest.json) · [Consumer test](consumer.stdout) · [Runtime tests](tests) · [Previous package](../checked-prepared-match-library)

## Packaged M1 comparison

The C11 runs measured each actor once per case and alternated which ran first. The ratio divides total Mech elapsed time by libdeflate elapsed time. The two result files keep every measured row. [Level 6](observations/level6.json) · [Level 12](observations/level12.json)

| Level | Suite | Wins | Mech s | libdeflate s | Ratio |
| --- | --- | ---: | ---: | ---: | ---: |
| 6 | fixtures | 67/81 | 0.039501 | 0.056726 | 0.6963× |
| 6 | silesia | 12/12 | 1.445375 | 1.881325 | 0.7683× |
| 12 | fixtures | 68/81 | 0.351112 | 0.487419 | 0.7203× |
| 12 | silesia | 11/12 | 27.995076 | 33.508591 | 0.8355× |

The packaged Silesia losses were x-ray at Level 12.

## Diagnostic comparisons

The instrumented reader trace found matching groups covered 34% of nci's input and 47% of samba's input. Most worker pages arrived on time. The four-match diagnostic covered all 12 inputs and took 1.447637 s against 1.881322 s, preserving every frozen stream. The release table above uses the standard archive. [Reader trace](diagnosis/reader-coverage.json) · [Page locking and the live hint](diagnosis/cache-and-hint.json) · [Tally update trials](diagnosis/promotion-and-tallies.json) · [Four-match diagnostic](diagnosis/compact-and-spread.json) · [Level 12 prefetch trial](diagnosis/level12-prefetch.json) · [Level 12 four-literal trial](diagnosis/level12-four-appends.json)

The indexed-history model independently rebuilt every halfword for the 1 MiB natural-data fixture and other test inputs. The resulting stripe reconstruction is available for the fixture optimization. [Indexed-history model results](diagnosis/indexed-epoch-reconstruction.json)

## Rebuild

Check out the [compiler revision](compiler.revision), build the standard CLI with the recorded configuration, then run the maintained two-level package recipe. The archived measurements use the pinned public benchmark drivers, libdeflate objects, fixtures, Silesia files, and reference outputs. [Build recipe and inputs](../checked-prepared-match-library#rebuild) · [Replay](replay) · [Checksums](files.sha256)
