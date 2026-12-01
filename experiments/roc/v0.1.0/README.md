# Roc 0.1.0: Benchmarks Game

This campaign measures the ten standard full workloads in two Roc execution
modes. The LLVM AOT programs are built with `roc build --opt=speed`. The
interpreter uses `roc run --opt=interpreter --no-cache`; all source loading,
checking and interpreter preparation are inside each fresh-process timer.
The initial eleven implementations include two handwritten regex matchers.
The candidate pool also includes public regex libraries and variants tuned for
speed or source length.

The compiler is the immutable [Roc 0.1.0 release](https://github.com/roc-lang/roc/releases/tag/0.1.0),
revision `ee835686f9eae076bee7422c26e7cf8deb20aa0e`. Its Apple Silicon release
archive and executable hashes, the basic-cli 0.28.1 platform pin, source hashes,
parent implementation identities and application line counts are recorded in
[toolchain.json](toolchain.json).

## Sources and work

The sources are ports of the retained Roc alpha4 implementations, rather than
new upstream Benchmarks Game submissions. Port generation used OpenAI Codex;
the exact underlying model identifier was not available. Historical parent
attributions remain attached to the parent profiles. The suite license applies
to locally authored changes; retained upstream attribution limitations are not
reclassified by this campaign.

Roc expresses each workload. The initial ports include their arbitrary-precision
integer arithmetic and ASCII regex matcher in application LOC. The regex library
candidates use either the public pure-Roc RE# or DFA packages, or a native
binding to Rust’s byte regex library. The native binding adds generic count and
literal replacement operations to basic-cli. Its source, dependency versions,
and build instructions are recorded in the [platform directory](native-regex-platform/).
Regex-redux uses the specified case-sensitive patterns, nine independent searches
and five ordered replacements. FASTA record
handling recognizes CR, LF and CRLF boundaries, comments and the exact THREE
record token. Fannkuch retains rotation-order enumeration, full prefix flips,
alternating checksum and maximum; its empty-permutation case is defined.

Source files use Roc 0.1.0's formatter. Canonical LOC follows the retained Roc
nonblank, noncomment source-line rule; no independent statements are packed onto
one line. Formatted application LOC is recorded separately with the formatter
version. Platform/runtime source is excluded, as it is for other languages.

## Qualification and measurement

The [interpreter results](interpreted-results.md) compare each completed Roc
cohort with the saved whole-process Mech interpreter timing. Each workload
shows the fastest measured interpreter program and the shortest checked source,
with a time for the shorter source once its full interpreter cohort finishes.
The [audit](optimization-audit.json) retains the speed/length tradeoffs, raw
samples, source bytes, gzip sizes and authored platform line counts. Source length
has two rankings. One counts formatted Roc application lines. The other also
counts custom platform bindings, including additions to existing platform files.
Each ranking identifies the programs for which no measured alternative is both
as short and as fast, with at least one strict improvement.
The [serial queue](../../../tools/qualification/roc_v01_interpreted.py) runs the
qualified candidates and reuses completed observations. Each workload keeps
its shortest candidates under both counting rules alongside its speed candidates.
If a compact source fails on the full input, its attempt remains in the audit
and the next shortest eligible candidate enters the timing queue. The interpreter
screen checks output on a common intermediate input in shuffled order. A source
advances to full size if it offers a speed/length tradeoff on either counting
rule or if its trial range overlaps the fastest source's range. Parallel
variants also run at full size so worker startup can amortize across the
complete workload. The published order uses the full-input medians.

Run `python3 tools/qualification/roc_v01_interpreted.py` to resume the
comparison. With a candidate name, the command measures that source directly.
With `--list`, it shows the selections supported by the current receipts.

FASTA performs a fresh LCG update and searches cumulative probabilities for
each random base. A trial that indexed a precomputed letter table is excluded
from both rankings. Its raw observations remain available with the
[source eligibility decision](source-eligibility.json) and the
[upstream workload specification](https://benchmarksgame-team.pages.debian.net/benchmarksgame/description/fasta.html).

The shared 149-case corpus covers all ten workloads, small/edge inputs and
invalid-IUPAC rejection. Both regex implementations are tested separately,
giving 312 fresh processes across the two modes. Successful outputs require
complete byte equality, except N-body's established two-finite-energy-lines
`tolerance <= 1e-8`. Invalid-IUPAC runs must exit 1, retain the already-written
`>r` header and identify the offending byte in stderr.

Full inputs and expected complete-output digests are the existing suite
workloads; no shortened or extrapolated result supplies a plotted timing.
Three fresh processes are planned per implementation and mode. Every build and
execution acquires `/tmp/mech-clbg-timing.lock`; processes run serially on AC
power with Low Power Mode off. Compiler/benchmark contention, failures and
timeouts prevent admission. Input generation, AOT compilation and post-exit
validation are outside timing. Fresh-process timing includes complete output to
a regular file, flushing and shutdown. Large verified outputs are removed after
validation; byte counts and SHA-256 receipts remain.

The controller is [roc_v01.py](../../../tools/qualification/roc_v01.py).
`build/report.json` records native builds. `bounded/report.json` records
conformance. Full measurement reports remain separate from those prerequisite
checks; successful compilation or bounded execution alone is not a timing.
