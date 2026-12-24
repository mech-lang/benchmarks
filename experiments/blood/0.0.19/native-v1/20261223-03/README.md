# Blood 0.0.19 native AOT on Apple M3

Each median covers eight full-size runs on AC power. Program order and which executable ran first in each pair alternated between rounds. The shared timing lock allowed one process at a time. All 149 bounded cases passed. Every measured process returned the expected status, output length and SHA-256 digest. These provisional measurements are excluded from rankings.

The [whole-process runs](runs.json) start before process launch and end after exit. They include startup, input, computation, output and shutdown. Verification happens afterward. The [execution runs](execution-runs.json) use separate timing builds and an internal monotonic clock. Both windows include reading standard input and writing the answer.

| Program | Whole process (s) | Range (s) | Execution (s) | Range (s) | Peak RSS (MiB)¹ |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Binary trees](../../source/fast/binarytrees.blood) | 0.204978 | 0.201674–0.211346 | 0.190100 | 0.188343–0.199488 | 271.4 |
| [Fannkuch-redux](../../source/fast/fannkuchredux.blood) | 1.605786 | 1.599078–1.652313 | 1.589301 | 1.583018–1.623891 | 2.9 |
| [FASTA](../../source/fast/fasta.blood) | 0.594047 | 0.592636–0.610046 | 0.579488 | 0.578655–0.581075 | 1.8 |
| [K-nucleotide](../../source/fast/knucleotide.blood) | 0.758071 | 0.748940–0.777440 | 0.760570 | 0.755085–0.780236 | 336.9 |
| [Mandelbrot](../../source/fast/mandelbrot.blood) | 0.228968 | 0.227275–0.256527 | 0.214153 | 0.212923–0.216971 | 33.4 |
| [N-body](../../source/fast/nbody.blood) | 1.196233 | 1.190634–1.199835 | 1.176911 | 1.176393–1.185469 | 1.8 |
| [Pi digits](../../source/fast/pidigits.blood) | 0.392267 | 0.390729–0.393923 | 0.378195 | 0.378025–0.378372 | 3.2 |
| [Regex-redux](../../source/fast/regexredux.blood) | 0.253685 | 0.248266–0.259745 | 0.236525 | 0.226473–0.242614 | 268.0 |
| [Reverse complement](../../source/fast/revcomp.blood) | 0.100201 | 0.095873–0.106792 | 0.084256 | 0.083500–0.085520 | 244.2 |
| [Spectral norm](../../source/fast/spectralnorm.blood) | 0.059028 | 0.057086–0.061221 | 0.044375 | 0.044289–0.045616 | 3.0 |

¹ Median peak resident memory of the uninstrumented processes.

## Measurement and reproduction

All ten program sources, manifests, compiled executables and timing builds match the [preceding AC run](../20261223-02/). The [toolchain record](toolchain.json) pins the compiler, upstream library tree and release build commands. The [bounded checks](bounded.json) ran again before measurement.

The [timing builds](execution-build.json) bracket the workload with two calls to [the monotonic clock](https://github.com/anomalyco/blood/blob/2d107f137191b2c89b36998034017627a48fbf34/std/perf.blood). The clock starts after argument parsing or before the first input read. N-body starts immediately before the initial energy observation. Timing includes program-level worker setup and ends after the final standard output write.

Build the timing variants using the pinned compiler and upstream checkout.

```sh
python3 tools/qualification/blood_execution.py "$BLOOD/blood" "$UPSTREAM" "$PROBES"
```

Run the recorded commands with the same arguments, input files and environment as the original programs. Redirect stdout and stderr to regular files. Divide the integer following `BLOOD_AOT_EXECUTION_NS` on stderr by 1,000,000,000 for seconds. The `execution_seconds` field records that duration.

Each timing window uses fresh processes. Subtracting the two medians cannot isolate startup cost. The raw records preserve timestamps and the first or second position in each pair. The per-language commands reproduce the measurement boundaries independently.
