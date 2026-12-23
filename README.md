# Mech benchmarks

A benchmark suite comparing execution time and source size across programming languages, with an interactive explorer for results and source code.

**[Explore the benchmarks](https://mech-lang.org/benchmarks/)**

**[Track Mech over time](https://mech-lang.org/metrics/)**:
repeatable compiler/runtime campaigns, version comparisons, memory and native
code size, with downloadable sources and raw observations. See the
[campaign guide](suite/README.md) to add the next run.

The [PolyBench optimization video sources](experiments/mech/polybench-optimization-video-v1/README.md)
include the archived timing snapshot and the renderer used for the published video.

**[Project metrics](https://mech-lang.org/metrics/project/)** tracks source size,
test-file inventories, dependencies, CI observations and repository activity for
explicit revisions. See the [project metrics guide](suite/project-metrics.md).

The catalog contains 65 execution variants across 55 language families. All 65 variants have ranked timing samples. The suite covers ten workloads: binary trees, fannkuch-redux, FASTA, k-nucleotide, Mandelbrot, N-body, pi digits, regex-redux, reverse complement, and spectral norm. Implementations span interpreted, JIT-compiled, and ahead-of-time compiled execution. Results include individual timing samples, source hashes, output validation, and measurement provenance.

## Explore the results

Compare runtime and lines of code, inspect programs and their recorded samples, and filter by workload, language, release year, or language characteristics. Chart layers show individual samples, language summaries, density, and global statistics. Ratios use each workload's fixed best recorded baseline.

The **[Data view](https://mech-lang.org/benchmarks/#v=1&view=data)** lists every recorded run across the full retained implementation inventory. Sort columns, search, apply the sidebar filters, or select individual rows. Implementation links open source and timing details. Download the entire dataset, filtered rows, or selected rows as CSV or JSON; JSON includes matching source files and program metadata. Exports cover all pages and retain full numeric precision. Shared timing aliases identify the same recorded observations once. Copy link preserves the filters, sort, page, row selection and open source.

The [methodology](docs/methodology.md) describes timing boundaries, source counting, library use, and comparison rules. [Mech's optimization history](docs/optimizations.md) connects compiler and runtime changes to their measured effects.

The [implementation audit](experiments/implementation-audit/v1/README.md) separates
unchanged published submissions from local implementations and adaptations,
records source reviews and measured improvements, and identifies remaining
optimization questions. Fastest and smallest endpoints are winners among the
retained qualified candidates; further improvements remain possible.

[Complementary source measures](docs/source-metrics.md) expose application and
submitted bytes, deterministic gzip size and pinned BPE token counts alongside
retained application LOC, qualified formatted LOC and qualified logical units.
The six chart options keep unavailable counts blank. Native logical-source
qualification covers 80 exact profiles under the separate
[Python/Julia](experiments/source-normalization/v2/README.md) and
[Clojure](experiments/source-normalization/clojure-v1/README.md) and
[Mech](experiments/source-normalization/mech-v1/README.md) owner policies;
other source families await equivalent checks. Each measure has explicit limits.

[Reproduction records](docs/reproduction.md) expose recorded versions, build commands, runtime settings, inputs and gaps. [Implementation authorship](docs/authorship.md) distinguishes published sources,
local AI adaptations and generated programs. The data view and exports include
verified model IDs, original attribution, license terms and explicit evidence gaps.

## Repository

| Directory | Contents |
| --- | --- |
| [benchmarks/](benchmarks/) | Workload definitions and chart baselines |
| [programs/](programs/) | Measured source bundles organized by language and workload |
| [results/current/](results/current/) | Program results and individual timing samples |
| [data/](data/) | Explorer dataset and language metadata |
| [site/](site/) | Interactive explorer source and tests |
| [docs/](docs/) | Methodology, language classifications, and optimization studies |
| [experiments/](experiments/) | Qualification protocols, active studies, and publication evidence organized by implementation |
| [archive/](archive/) | Detailed measurement reports and experimental evidence |

## Run locally

The [repeatable Mech suite](suite/README.md) adds current-compiler, resident,
memory and native build measurements with an interface for tracking results over
time. It uses existing compiler tests as coverage references and keeps dated
campaigns separate from the cross-language chart.

Python 3 is sufficient to build and serve the explorer:

```sh
python3 tools/serve.py --port 8766
```

Open <http://127.0.0.1:8766/benchmarks/>. To generate the static site without starting a server:

```sh
python3 tools/build_site.py
```

Generated files are written to `site/public/`.
Use **Copy short link** in the explorer to share the current visual state. The
address bar also updates automatically. Compact links retain active benchmarks,
languages, layers, comparisons, source inspectors and Data selections. Existing
links remain supported; larger selections still need longer links.
The **Mech over time** link opens `/metrics/`, with task/family
filters, compatible comparisons, source, contracts and raw fork observations.

## Validate the dataset and explorer

```sh
python3 tools/export_catalog.py
python3 tools/test_export_catalog.py
# Recreate the three hash-checked BQN pilot inputs in a fresh checkout.
python3 tools/qualification/bqn_reference_inputs.py
python3 -m unittest discover -s tools/qualification -p 'test_native_publication.py'
mkdir -p experiments/bqn/optimization-v1/.build
for item in experiments/bqn/optimization-v1/reference-inputs/*.fasta.gz; do
  gzip -dc "$item" > "experiments/bqn/optimization-v1/.build/$(basename "$item" .gz)"
done
python3 tools/verify_repository.py
python3 tools/test_build_site.py
python3 tools/test_authorship.py
python3 tools/audit_authorship.py --check
python3 tools/build_site.py
node site/tests/data_projection.mjs data/benchmarks.json site/public/data.json
node site/tests/layers.mjs
node site/tests/rankings.mjs
node site/tests/languages.mjs data/benchmarks.json
node site/tests/publication.mjs
node site/tests/benchmark_traits.mjs
node site/tests/density.mjs
node site/tests/view_state.mjs
node site/tests/compact_links.mjs
node site/tests/sample_data.mjs
python3 -m unittest discover -s tools/tests -v
node site/tests/campaigns.mjs
```

With Playwright and Chrome installed, `node site/tests/sample-table.mjs site/public`
checks the table, source links, desktop/mobile layouts, shared selections and
downloaded CSV/JSON contents in isolated browser contexts.

These commands export and check recorded results. Running the benchmarks requires the toolchains and dependencies specified in the measurement reports. Measurements run sequentially, without competing benchmark or compilation jobs.

The [explorer performance audit](docs/explorer-performance.md) describes browser
payload projection, rendering changes and their validation. Complete measurement
evidence remains in the canonical catalog.

See [coverage status](docs/status.md) for published results and remaining
qualification work.

## License

Repository code is licensed under [Apache-2.0](LICENSE). Third-party benchmark submissions retain their respective licenses and attribution.
