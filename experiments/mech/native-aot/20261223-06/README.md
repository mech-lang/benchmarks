# AC-power native process measurements

The compiler batches record-body rows only after proving their framing bytes. Unproved rows retain the general scanner. All ten Mech sources and numerical build settings are unchanged from the preceding snapshot. No relaxed floating-point build option is enabled.

Eight serial rounds on an Apple M3 include process startup, input, computation, output and shutdown. Each process ran alone under the shared timing lock. The benchmark order reversed every other round, and executable order alternated between rounds. Every complete output matched its pinned bytes and hash. All 149 bounded input cases passed. Compilation and output verification are outside the timing boundary.

These are provisional observations, excluded from published rankings. They form a separate AC-power cohort and are not pooled with earlier battery measurements. Battery charge rose from 88% to 89% during the paired trials.

| Program | Median (s) | Range (s) | Median peak RSS (MiB) |
| --- | ---: | ---: | ---: |
| [binarytrees](../20261223-01/source/binarytrees.mec) | 0.160147 | 0.156723–0.163873 | 298.6 |
| [fannkuchredux](../20261223-02/source/fannkuchredux.mec) | 1.338706 | 1.322443–1.408016 | 6.2 |
| [fasta](../20261222-05/source/fasta.mec) | 0.307912 | 0.300537–0.309665 | 8.3 |
| [knucleotide](../20261222-05/source/knucleotide.mec) | 0.441494 | 0.416270–0.482424 | 194.8 |
| [mandelbrot](../20261223-02/source/mandelbrot.mec) | 0.183485 | 0.180476–0.184380 | 32.3 |
| [nbody](../20261223-02/source/nbody.mec) | 1.049273 | 1.043234–1.056626 | 1.6 |
| [pidigits](../20261222-05/source/pidigits.mec) | 0.281445 | 0.280592–0.283242 | 7.3 |
| [regexredux](../20261222-05/source/regexredux.mec) | 0.136625 | 0.134701–0.148598 | 329.0 |
| [revcomp](../20261222-05/source/revcomp.mec) | 0.084946 | 0.081183–0.088167 | 200.2 |
| [spectralnorm](../20261222-05/source/spectralnorm.mec) | 0.056042 | 0.051794–0.057541 | 7.3 |

## Compiled execution after startup

These are AOT execution timings, not interpreter timings. The emitted workload objects are unchanged. Timing-only hosts use a child monotonic clock after host preparation and stop after the complete output is flushed. Input reading, computation, work allocation and output remain in this window. Numeric arguments and predecoded descriptors are prepared before entry. The grid host includes output allocation and worker launch. Process loading and final host destruction are excluded.

Eight additional full-size runs per program passed complete output checks. The adjacent [execution records](execution-runs.json) retain the exact boundary for each host, its source and object hashes, and both internal execution time and the surrounding process time. Internal timings come from separate probe runs; subtracting independently measured medians does not identify an exact startup cost.

| Program | Median execution (s) | Range (s) |
| --- | ---: | ---: |
| binarytrees | 0.140252 | 0.138203–0.161183 |
| fannkuchredux | 1.311309 | 1.291145–1.333488 |
| fasta | 0.291094 | 0.288648–0.302872 |
| knucleotide | 0.422813 | 0.406730–0.527626 |
| mandelbrot | 0.169920 | 0.169048–0.179978 |
| nbody | 1.033664 | 1.033294–1.085142 |
| pidigits | 0.264465 | 0.264070–0.279996 |
| regexredux | 0.116790 | 0.115624–0.133272 |
| revcomp | 0.069164 | 0.065749–0.130785 |
| spectralnorm | 0.038506 | 0.038251–0.050235 |

Reproduce after a complete source build and validation:

```sh
python3 tools/qualification/mech_aot_execution.py "$BUILD" "$PROBES"
python3 tools/qualification/mech_aot_execution_run.py "$BUILD" "$PROBES" "$VALIDATION" "$INPUTS" execution.json --samples 8
```

The [Advent benchmark harness](https://github.com/mech-lang/advent-of-code/blob/2026/day-01/benchmark.py) separates launch-to-exit from first-input-read-to-answer timing. These stdin and argument-driven programs use the native entry boundary described above, retaining their regular-file input/output setup.

Build commands, compiler versions, source hashes, binary hashes, runtime environment settings, input pins, output hashes and UTC timestamps are retained in the adjacent JSON records.

Reproduce with the native build procedure and `--snapshot 20261223-06`, using the pinned compiler revision in [build.json](build.json). [Validation](validation.json) additionally retains one complete full-size check per program before the eight paired rounds.

The exact measured timing hosts and their descriptor inputs are retained in [timing-hosts](timing-hosts).

## Repeat of compiled execution measurements

The [repeat observations](execution-repeat.json) use the same ten [timing binaries](execution-build.json) and clock boundaries as the first execution series. In each of eight rounds the program ran alone, alternating first and second position with another implementation. Program order reversed each round. Each execution passed the complete output check. These samples are separate from the earlier eight observations and from launch-to-exit measurements.

| Program | Median execution (s) | Range (s) |
| --- | ---: | ---: |
| binarytrees | 0.139408 | 0.138381–0.162342 |
| fannkuchredux | 1.322371 | 1.299281–1.404857 |
| fasta | 0.303003 | 0.288539–0.363842 |
| knucleotide | 0.427694 | 0.420741–0.440559 |
| mandelbrot | 0.170223 | 0.169549–0.176571 |
| nbody | 1.033680 | 1.033452–1.037196 |
| pidigits | 0.264394 | 0.246984–0.266634 |
| regexredux | 0.118032 | 0.116577–0.124414 |
| revcomp | 0.067229 | 0.065685–0.068660 |
| spectralnorm | 0.038221 | 0.038059–0.046571 |
