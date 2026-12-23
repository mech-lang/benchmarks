# AC-power native process measurements

Blood 0.0.19 and all ten fastest sources match the recorded compiler and source hashes from the preceding snapshot. The compiler release archive, executable and upstream regex tree were verified before rebuilding. Each executable uses `build --release --opt 3`.

Eight serial rounds on an Apple M3 include process startup, input, computation, output and shutdown. Each process ran alone under the shared timing lock. The benchmark order reversed every other round, and executable order alternated between rounds. Every complete output matched its pinned bytes and hash. All 149 bounded input cases passed. Compilation and output verification are outside the timing boundary.

These are provisional observations, excluded from published rankings. They form a separate AC-power cohort and are not pooled with earlier battery measurements. Battery charge rose from 88% to 89% during the paired trials.

| Program | Median (s) | Range (s) | Median peak RSS (MiB) |
| --- | ---: | ---: | ---: |
| [binarytrees](../../source/fast/binarytrees.blood) | 0.207704 | 0.203983–0.211428 | 271.9 |
| [fannkuchredux](../../source/fast/fannkuchredux.blood) | 1.607907 | 1.597491–1.628014 | 2.9 |
| [fasta](../../source/fast/fasta.blood) | 0.594092 | 0.588817–0.596477 | 1.8 |
| [knucleotide](../../source/fast/knucleotide.blood) | 0.752882 | 0.746297–0.756523 | 336.4 |
| [mandelbrot](../../source/fast/mandelbrot.blood) | 0.228827 | 0.227021–0.229534 | 33.4 |
| [nbody](../../source/fast/nbody.blood) | 1.193704 | 1.191778–1.198264 | 1.8 |
| [pidigits](../../source/fast/pidigits.blood) | 0.391923 | 0.391248–0.394802 | 3.2 |
| [regexredux](../../source/fast/regexredux.blood) | 0.252698 | 0.247754–0.256962 | 268.1 |
| [revcomp](../../source/fast/revcomp.blood) | 0.099608 | 0.097951–0.131640 | 244.2 |
| [spectralnorm](../../source/fast/spectralnorm.blood) | 0.058988 | 0.057218–0.064828 | 3.0 |

Build commands, compiler versions, source hashes, binary hashes, runtime environment settings, input pins, output hashes and UTC timestamps are retained in the adjacent JSON records.

## Compiled execution after startup

The [execution runs](execution-runs.json) measure the full workload inside the native executable. For each input, eight fresh processes ran on AC power in alternating order with a second implementation. Each program ran first four times and second four times. The input files matched the original checksums. All exit codes, output lengths and output SHA-256 digests matched the original runs. The program order reversed every round.

The [timing build](execution-build.json) uses the same sources, dependencies, compiler and release settings with two calls to [Blood's monotonic clock](https://github.com/anomalyco/blood/blob/2d107f137191b2c89b36998034017627a48fbf34/std/perf.blood). The clock starts after numeric argument parsing or before work on standard input. N-body starts after initial-state preparation and before the initial energy observation. The timer includes program-level worker setup and stops after the final [direct stdout write](https://github.com/anomalyco/blood/blob/2d107f137191b2c89b36998034017627a48fbf34/std/sys/host.blood#L306-L322). The timing line goes to stderr afterward.

Compile the timing variants from the repository root with the pinned release compiler and upstream Git checkout.

```sh
python3 tools/qualification/blood_execution.py "$BLOOD/blood" "$UPSTREAM" "$PROBES"
```

Run the recorded commands with the same arguments, stdin files and environment as the original programs. Redirect both output streams to regular files. Read the integer following `BLOOD_AOT_EXECUTION_NS` on stderr and divide by 1,000,000,000 for seconds. Use `execution_seconds` for these measurements. The surrounding `elapsed_seconds` includes the timing build's startup and shutdown and remains separate from the uninstrumented process measurements.

| Program | Median execution (s) | Range (s) |
| --- | ---: | ---: |
| binarytrees | 0.193929 | 0.187575–0.206652 |
| fannkuchredux | 1.604975 | 1.584163–1.704938 |
| fasta | 0.580143 | 0.559802–0.584935 |
| knucleotide | 0.746528 | 0.742590–0.767987 |
| mandelbrot | 0.215026 | 0.213977–0.225293 |
| nbody | 1.176604 | 1.175452–1.189516 |
| pidigits | 0.378091 | 0.369332–0.379514 |
| regexredux | 0.241710 | 0.233078–0.252599 |
| revcomp | 0.084834 | 0.083907–0.100628 |
| spectralnorm | 0.044417 | 0.044256–0.055132 |
