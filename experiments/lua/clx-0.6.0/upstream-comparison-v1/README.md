# clx source and published-result comparison

The compiled Lua entries and the retained Lua/LuaJIT entries solve the same
workloads, but generally use different application sources. Their timing ratios
do not isolate compilation from source-level differences.

Seven compiled sources derive from clx's pinned benchmark collection. Regex-redux
is byte-identical to the retained Lua application. Pi-digits changes only the GMP
module name from `c-gmp` to `gmp`, using the same binding. Reverse complement is a
separate local implementation. The other seven differ from the retained Lua
variants, beyond formatting or command-line handling. In particular, the retained
Mandelbrot and binary-trees sources support child-process parallelism, whereas
the clx sources are serial. The retained FASTA and reverse-complement programs
use runtime code generation; the clx alternatives do not.

## Published input sizes

The [pinned clx results](https://github.com/samyeyo/clx/blob/f2c0c8b19c860bcad14d2cf364777f26730a0e6a/doc/benchmarks.md)
use the scripts' default input sizes. These are smaller than the full Benchmarks
Game inputs in this repository. The published macOS table reports an Apple A18
Pro, macOS 26.6.2 and Clang 21. The local check uses the campaign's Apple M3,
macOS 26.2 and Clang 15. All times below are seconds, measured at the **upstream
default input**, as means of ten fresh processes after three warmups. The original
and adapted sources were both compiled with `--fast`; the adapted Mandelbrot also
uses `-ffp-contract=off`, as in the qualified full run.

| Workload | Upstream input | Full suite input | Published clx | M3 original | M3 suite adaptation |
|---|---:|---:|---:|---:|---:|
| nbody | 100,000 | 50,000,000 | 0.057 | 0.069194 | 0.070530 |
| mandelbrot | 600 | 16,000 | 0.020 | 0.026181 | 0.027939 |
| spectralnorm | 500 | 5,500 | 0.021 | 0.023532 | 0.026355 |
| binarytrees | 14 | 21 | 0.105 | 0.096141 | 0.095527 |
| fannkuchredux | 10 | 12 | 0.578 | 0.485787 | 0.492312 |
| fasta | 200,000 | 25,000,000 | 0.094 | 0.109378 | 0.100082 |
| knucleotide | 20,000 | 25,000,000 | 0.039 | 0.043569 | 0.043856 |

Mandelbrot input is image width/height, spectral-norm input is matrix dimension,
binary-trees input is depth and fannkuch input is permutation length. The FASTA
and k-nucleotide inputs are the FASTA generator's N; N-body input is step count.
These parameters do not all scale linearly with computational work.

Every original compiled program and every suite adaptation produced byte-identical
output to the original program under Lua 5.5.1 at these default sizes. Each of the
182 compiled processes exited successfully. Compilation and execution were serial
under the shared benchmark mutex, with competing-work and power checks.

The published and local small-input timings are of comparable magnitude, with
hardware, compiler and process-measurement differences. They are not exact
numerical reproductions. The much larger full-suite times are measured at the
full-suite inputs and must not be compared directly with the page's small-input
times. The upstream `pi.lua` and `regexdna.lua` are different workloads from
pi-digits and regex-redux and are excluded from this comparison.

[report.json](report.json) retains commands, source identities, output hashes,
warmups, all observations, CPU time, RSS, host metadata and source matches for
both retained Lua variants. [controller.py](controller.py) performs the check
using the pinned clx checkout and existing qualified application binaries.
These verification observations are not added to the full-workload chart and
do not establish the fastest available clx implementation.
