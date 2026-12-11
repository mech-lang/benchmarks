# Reusing checked work calculations on Apple M1

A checked byte program now remembers the work bound for its last pair of initialized lengths. Every invocation still validates the loans, checks its stack and memory limits, and debits its own work account. A changing length or a contended cache uses the original expression. [Runtime change](https://github.com/mech-lang/mech/commit/fcb1ee7e5898d321d90229139e4fd299304938bb)

The two-level archive has SHA-256 `f34127ebb9e75366771df8b15b2f99eb5a53996387b3d672e34722d94c19e2e6`. Both native program objects are byte-identical to the preceding package. The C11 consumer reported the same exact work and backing denial boundaries. All 186 frozen streams, including supplied prefixes, matched and inflated independently. Seven Level 6 fixture streams are smaller than libdeflate and the other 179 streams are byte-identical. [Package](mechdeflate.tar.gz) · [Manifest](manifest.json) · [Build and run identities](bindings.json) · [C11 consumer output](consumer.stdout)

## One prepared pass over the fixtures

The two archives each had one correctness call and one measured call per fixture and actor. The first actor alternated by fixture. The prior archive ran first for Level 6 and the candidate ran first for Level 12. Times sum the calls. The ratio is Mech elapsed time divided by libdeflate elapsed time. [All observations and precheck times](observations) · [Totals](totals.json)

| Level | Archive | Wins | Mech ms | libdeflate ms | Time ratio |
| --- | --- | ---: | ---: | ---: | ---: |
| 6 | Prior | 68/81 | 27.769 | 46.645 | 0.5953× |
| 6 | Work reuse | 74/81 | 32.793 | 52.806 | 0.6210× |
| 12 | Prior | 76/81 | 351.070 | 487.653 | 0.7199× |
| 12 | Work reuse | 75/81 | 350.595 | 487.006 | 0.7199× |

The Level 6 candidate picked up six fixture wins in this pass while both implementations took more time overall. Level 12 aggregate ratios differed by less than 0.0001×. One prepared pass leaves the stable win counts unresolved.

A short work-denial test isolated the changed operation. Each archive alternated lengths 1,024 and 1,025 with a four-byte prefix, called each shape twice, and returned status class 4 before entering the encoder. Each archive ran in both orders with 64 samples at each level and order. Median repeated-length call time moved from 2.333–5.750 µs to 0.125–0.208 µs at Level 6 and from 0.542–0.917 µs to 0.084–0.125 µs at Level 12. Those measurements cover the work check and return through the public API. [Raw work-denial samples and medians](work-denial) · [Test source](replay/work-denied-latency.c)

## One call per Silesia file and actor

The candidate and pinned libdeflate ran once per file. The first actor alternated by file. [Level 6 rows](observations/reused-6-silesia.json) · [Level 12 rows](observations/reused-12-silesia.json)

| Level | Wins | Mech s | libdeflate s | Time ratio |
| --- | ---: | ---: | ---: | ---: |
| 6 | 0/12 | 2.949024 | 1.881090 | 1.5677× |
| 12 | 11/12 | 28.197951 | 33.523796 | 0.8411× |

## Worker packet replay

A separate test passes the ordinary 18-word fill packet to the recovered page reader. The reader checks the current input loan, both initialized row extents, disjoint buffers and the exact complete-page interval before installing a snapshot. It installed 11,297 prepared pages and used the original serial fill on 1,609 pages. Both history rows matched the independent recurrence for every page. All 72 altered packets were refused. The public archive continues to use the serial encoder. [Worker sources and observations](worker) · [Preceding checked worker build](../checked-epoch-history/worker/replay.sh)

## Checks and replay

All 219 focused tests passed. The recorded package contains its headers, reports, source, compiler configuration and compile limits. [Focused test logs](tests) · [Runtime source hashes](runtime-source.sha256)

Use the relocated archive for the C11 check. The recompilation command takes a clean checkout of the runtime revision, the exact CLI in `compiler.revision`, the restored assembled Level 6 source and a fresh absolute output directory.

```sh
shasum -a 256 -c files.sha256
bash replay/check-archive.sh "$PWD/mechdeflate.tar.gz" "$CHECKOUT" "$FRESH_CHECK"
bash replay/rebuild.sh "$CHECKOUT" "$COMPILER" "$WINNING_LEVEL6" "$FRESH_PACKAGE"
```

For the worker test, first rebuild the preceding diagnostics and use their output directory containing the compiled callbacks. Then pass the directory with the matching `mech_core` dependency, that worker directory, a fresh output path, the pinned corpus manifest and the unpacked corpus.

```sh
bash worker/replay.sh "$CORE_DEPS" "$PRECEDING_WORKER" "$FRESH_WORKER" "$CORPUS_MANIFEST" "$SILESIA"
```
