# Level 6 single-block parsing on the M1

The grouped-codebook build recorded **63 of 81 wins in both timing
orders** in a full comparison. The paired baseline also won 63, with
the same winning fixtures. All 81 streams reproduced the prior Mech
build, independently decoded, and preserved their destination prefixes.
Seventy-four were byte-identical to libdeflate and seven were smaller.
Mech produced 2,555,263 bytes, and libdeflate produced 2,555,922.

| Fixture | Prior Mech, forward / reverse | New Mech, forward / reverse | libdeflate, forward / reverse | New time over libdeflate | Mech time reduction |
| --- | ---: | ---: | ---: | ---: | ---: |
| `prefix-natural-4096` | 58.76 / 58.72 µs | 50.95 / 51.11 µs | 27.08 / 27.22 µs | 1.883× | 13.4% |
| `prefix-natural-8192` | 136.67 / 136.80 µs | 125.17 / 125.39 µs | 59.28 / 59.17 µs | 2.111× | 8.4% |
| `reymont-prefix-1024` | 12.36 / 12.43 µs | 12.70 / 12.64 µs | 13.12 / 12.91 µs | 0.974× | −2.1% |
| `prefix-natural-1024` | 12.40 / 12.40 µs | 12.69 / 12.68 µs | 13.00 / 13.17 µs | 0.975× | −2.3% |
| `prefix-natural-1048576` | 22.24 / 22.25 ms | 22.47 / 22.44 ms | 12.84 / 12.96 ms | 1.741× | −1.0% |

Each trial used three cycles of all six actor orders after warmup in
each traversal. The full run covered all 81 fixtures. Each exploratory
timing run covered the 18 prior losses and eight winning controls.
Silesia remains the holdout.
[Counts, times, and per-fixture margins](summary.json) ·
[Timing blocks, stream checks, samples, and model results](observations.json.gz)

Inputs shorter than 10,000 bytes cannot reach the reference split
threshold on both sides of a split. The corresponding mixed-input
route uses one dictionary and a single block. It compares up to eight
prefix bytes at once, batches four overlapping refill keys, tallies
frequencies while parsing, and builds the codebook directly from
nonzero counters. The exact search model reproduced both real token
sequences and matched the original decisions on 252 generated inputs.
Independent native checks covered another 135 generated inputs from
2,048 to 10,001 bytes, including both dispatch boundaries.
[Exact match model](diagnostic/medium-reference-cost.py) ·
[Native verification helper](verify-medium-workers.py)

The CPU samples placed 523 of 1,499 main-thread samples at 4 KiB and
645 of 1,534 at 8 KiB in the literal-seek and history-refill phases.
The native phase records and full samples are in the observation archive.

## Smaller-output trial

Keeping eight recent four-byte candidates and one eight-byte candidate,
then allowing a match to reclaim up to two pending literals, reproduced
the model's token sequences on both text inputs. It produced **994
versus 1,002 bytes** at 4 KiB and **2,369 versus 2,373 bytes** at 8 KiB.
All 81 size checks passed, with 72 identical streams and nine smaller
streams. The total was 2,555,251 bytes. The timing screen recorded
**2.755×** and **3.405×** libdeflate time for the two inputs, respectively.
The grouped-codebook build remains the faster qualified candidate.
[Recent-position cost model](diagnostic/medium-recent-heads.py) ·
[Smaller-output source](medium-recent.mec.gz)

## Replay

Both workers were built with Cranelift. Canonical bytecode replay
reproduced each native object and worker byte for byte. Both replayed
workers independently decoded all 81 streams. The recent-position
worker and its replay also matched on 135 generated inputs.
Use the compiler and linker inputs recorded in the
[build identities](build-pins.json) and the
[prior build recipe](../short-pipeline-trials/README.md).

```sh
gzip -dc medium-local-codebook.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
```

[Saved compiler settings](compiler.mcfg) ·
[Grouped-codebook source](medium-local-codebook.mec.gz) ·
[Grouped-codebook bytecode](medium-local-codebook.mecb.gz) ·
[Smaller-output bytecode](medium-recent.mecb.gz) ·
[All trial sources](trial-sources.json.gz)
