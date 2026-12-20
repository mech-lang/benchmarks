# One mapping threshold for all supported alignments

Check the [runtime patch](runtime.patch) against f8ee48d4e1. macOS previously chose a 16-page minimum for a four-byte alignment and 64 pages for the others. Use the existing 64-page minimum for every alignment the OS page satisfies. Preserve the distinction between private zeroed scratch and transferable output, the charge for the complete requested size, all failure and cleanup paths, and the current work and stack checks. No compressor sources, tunings, compiler passes or public interfaces change.

## Before timing

- Test sizes below, at and above the minimum for every power-of-two alignment through one greater than page alignment. Inject denial at the mapping call to observe which requests reach it. The standalone [before](before.log) and [after](after.log) checks use the exact zero_pages module, one shared test and stand-in error codes. At 524,288 bytes and alignment four the old implementation reached the denied mapping. Also run the full native test selection in the crate with real status codes, debug assertions and overflow checking.
- [Count affected requests](census.csv) from the prior [untimed allocation census](../../call-profiles/range-allocations/README.md). None of 71 mappings across 12,891 allocations on 162 tuned inputs is below 64 pages. This predicts no direct allocator change on those inputs. It leaves full files, default settings and other input lengths open.
- Reuse the exact [tuned](../proof-17/17-manifest.json) and [default](../proof-17/default17-manifest.json) checked objects, generated wrappers, headers, allocator and compiler identity from run 17. Change only the independently compiled runtime in each [link](../link_host.py). Use the canonical native program runtime feature and 12 inline owner records. Verify each input and preserve the new runtime, archive, worker, compiler, consumer and peer hashes. Check differential capacity, budget and denial behavior, overlapping calls, shared contexts, output lifetimes and public C usage.

## Run and replay

Commit both freezes before timing. Run [equal setup v3](../../PLAN.md) once on the Apple M1 for [tuned](../../native28.json) and then [schema-only default](../../nativedefault28.json) with no other tests, builds, profilers or benchmarks in progress. Keep both matched lifetimes, 81 fixtures and 12 Silesia files per level, the original order, four alternating controls and all v3 output and inflation checks. Both reuse and fresh count. Replay both raw files in fresh directories and require identical ledgers and reports. Report total process CPU and thread counts with wall times and retain every loss. Also audit paired within-round differences without replacing the original verdicts. Compare both configurations against the matching run 17 configuration.

From the equal-setup-v3 directory, use [compressed_cli.py](../compressed_cli.py) for freeze and collection. Reproduce the comparisons in unused output directories.

```sh
python3 -B history-workers/proof-28/census.py 16384
python3 -B history-workers/compare_configs.py results/m1-baseline results/m1-native17 results/m1-native28 results/m1-nativedefault28 history-workers/comparison-28 history-workers/proof-28
python3 -B history-workers/proof-16/summarize.py history-workers/comparison-28
python3 -B history-workers/proof-28/deltas.py history-workers/comparison-28
```
For the signed paired audit of the four complete transcripts, run `python3 -B history-workers/proof-28/paired.py history-workers/comparison-28`. It checks both new link manifests against the previous inputs and validates the two new freezes against the worker identities.
