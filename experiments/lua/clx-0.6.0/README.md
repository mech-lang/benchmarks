# Lua ahead-of-time compilation with clx

This campaign compiles all ten Benchmarks Game workloads to native executables
with clx 0.6.0, pinned at `f2c0c8b19c860bcad14d2cf364777f26730a0e6a`.
clx targets Lua 5.5.1 and generates C++ compiled by Apple Clang. Its `--fast`
configuration is used. Dynamic Lua loading and the optional Lua interpreter
bridge are disabled. The PCRE2 library performs its normal regex JIT work during
each regex-redux process.

## Sources and libraries

Seven applications come from the exact clx revision under [upstream/](upstream/).
The upstream comments retain the earlier authors and specific source citations.
Workload arguments replace fixed defaults. K-nucleotide reads stdin, recognizes
the THREE record and prints absent query counts as zero. FASTA uses the suite's
strict cumulative-probability boundary. Mandelbrot disables floating-point
contraction for byte-identical PBM output. No workload size is reduced.

Pi-digits reuses the retained Mike Pall / Wim Couwenberg Lua #6 application and
the existing general GMP binding. Regex-redux reuses Jeremy Zerfas's Lua #1
application with upstream Lrexlib 2.9.4 and PCRE2. Both bindings compile against
clx's C API and link into the native executable. Their benchmark algorithms
remain Lua. Reverse complement is a local Lua implementation using standard
string, table and buffered I/O operations.

[toolchain.json](toolchain.json) records exact sources, modifications, compiler
and library versions, build flags and source hashes. The clx MIT license is
retained, as is Lrexlib's license. Earlier Benchmarks Game submissions retain
their BSD terms and attribution. Local modifications and the locally authored
reverse complement use the repository's Apache-2.0 license. Exact AI serving
model identifiers are unavailable and are not inferred from the tool name.

The reusable GMP compatibility source is attached to pi-digits for inspection
and submitted-source accounting. It is classified as runtime support, following
the suite's current source-accounting policy. Compiler-generated C++, the clx
runtime, GMP and unmodified upstream Lrexlib are library/toolchain dependencies.
They are excluded from application LOC. Application LOC, submitted bytes and
gzip measurements retain their separate meanings.

## Measurement

All 149 cases in the shared independent bounded corpus pass. Each full workload
has three fresh executable processes. Wall time begins before process creation
and ends after exit, including startup, input, computation, complete output and
shutdown. Compilation and post-exit output checking are outside that interval.
Every full output is checked against the suite's complete byte count and
SHA-256, with the standard finite-energy tolerance for N-body.

Builds and measurements acquire `/tmp/mech-clbg-timing.lock`. Workloads run
serially on the Apple M3 with AC power and low-power mode disabled. The runner
checks for competing compiler and benchmark processes. Reports retain individual
observations, CPU time, peak RSS, executable hashes and environment checks.
Historical language measurements are preserved. Ratios to Mech AOT use its
retained full-workload medians, rather than a newly measured control cohort.

## Comparison with other Lua entries

The clx sources generally differ from the retained Lua/LuaJIT variants. The
[upstream comparison](upstream-comparison-v1/) records those identities, the
smaller input sizes used on clx’s published results page and a serial ten-run
check of the original and adapted sources at those sizes. These are verification
measurements; full-suite chart observations remain unchanged.

## Reproduction

Build clx from the pinned revision using the commands in `toolchain.json`.
Install the recorded GMP and PCRE2 versions. Relocate the paths in the retained
build records for the new checkout and toolchain location. Recompile the generic
bindings using `library-build.json`, then build the applications:

```sh
python3 tools/qualification/clx_run.py --mode build --output BUILD_REPORT
python3 tools/qualification/clx_run.py --mode bounded --output BOUNDED_REPORT
python3 tools/qualification/clx_run.py --mode input --output INPUT_REPORT
python3 tools/qualification/clx_run.py --mode full --output FULL_REPORT \
  --bounded-report BOUNDED_REPORT/report.json \
  --input-large INPUT_REPORT/large/stdout.bin \
  --input-regex INPUT_REPORT/regex/stdout.bin
```

Each report directory must be new. The full runner verifies the retained bounded
report and the exact source/executable hashes before measuring. Preserve all
observations and validate every full output when reproducing the campaign.
Large stdout files are removed after verification or kept locally as inputs.
Their sizes and hashes remain recorded.

## Recorded medians

All times are seconds. Mech multiples use its retained Apple M3 AOT medians.

| Workload | Lua clx | Mech AOT | Lua / Mech AOT |
|---|---:|---:|---:|
| N-body | 28.645385 | 1.039486 | 27.557× |
| Mandelbrot | 11.692400 | 0.442217 | 26.440× |
| K-nucleotide | 29.591948 | 0.513828 | 57.591× |
| Spectral norm | 1.739430 | 0.086075 | 20.208× |
| Reverse complement | 12.999462 | 0.122859 | 105.808× |
| Fannkuch-redux | 76.191164 | 1.702457 | 44.754× |
| FASTA | 10.698192 | 0.541193 | 19.768× |
| Binary trees | 22.677651 | 0.394411 | 57.497× |
| Regex-redux | 2.156220 | 0.489612 | 4.404× |
| Pi digits | 0.389559 | 0.290062 | 1.343× |
