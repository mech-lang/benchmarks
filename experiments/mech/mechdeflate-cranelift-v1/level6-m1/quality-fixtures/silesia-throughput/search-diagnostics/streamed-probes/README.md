# Bounded prepared matches and history refill on M1

The best parallel run that won all 81 fixtures took **1.487020 s** across level 6 Silesia, with **1.912114 s** for the matched libdeflate run. It won 11 of 12 Silesia files in both orders. The gap to the 1.068877 s target is 0.418143 s.

The producers retain one history per stripe of eight adjacent pages. A producer can prepare up to 48 pages ahead of the encoder. After completing its reads, the encoder publishes its current page and sends older lookups through the ordinary parser. Producers can then reuse the retired buffers. The bounded result allocated at most 48 record buffers, totaling 6 MiB. A measured Mozilla invocation peaked at 78.0 MiB, compared with 462.5 MiB for the previous unbounded experiment. [Previous experiment](../probe-encoder/README.md)

| Build | Mech | Paired Mech | libdeflate | Fixture wins in both orders | Silesia wins in both orders | Mozilla peak |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Bounded matches | 1.487020 s | 1.806341 s | 1.912114 s | 81/81 | 11/12 | 78.0 MiB |
| Input checks moved to parser entry | 1.585599 s | 1.910337 s | 2.024855 s | 81/81 | 11/12 | 78.1 MiB |
| Prepared history refill | 1.422964 s | 1.798031 s | 1.905380 s | 80/81 | 11/12 | 90.0 MiB |

All builds reproduced the frozen streams across 81 fixtures and 12 Silesia files. Seven fixture streams were smaller than libdeflate’s and 74 were identical. All 12 Silesia streams matched libdeflate byte for byte at 67,509,984 bytes.

The prepared-history build lost `prefix-natural-131072` in the reverse traversal. Its paired time ratio was 1.12425×, and the concurrently measured frozen control’s ratio was 1.15760×. The bounded and prepared-history builds load the same small-input library by SHA-256. The forward ratio for the fixture was 0.97920×. All measured blocks are retained.

The separate two-producer screen took 1.478339 s for Silesia with the bounded worker. That screen measured the corpus in both orders. [Per-file and per-order scores](summary.json) · [Every measured block and stream check](observations.json.gz)

## History snapshots

In samples of the encoder thread for the build with entry checks, history refill accounted for about 261 ms when weighted by unprofiled corpus time. The history witness compared every complete page after the initial epoch. It matched the full head row and both predecessor slices byte for byte across 12,906 pages. Each producer starts on an epoch boundary and refills the preceding 32 KiB, so rebasing discards earlier head values before the first prepared snapshot.

The encoder copies the snapshot only for a full aligned page of the active input with ready records. It imports the full head table and the two predecessor slices written by that refill. The original kernel handles other calls. The counted run imported 12,302 pages across Silesia. Seven additional inputs covered the size cutoff, partial pages, and ring boundaries at one, two, and four producers.

## Rebuild

Replaying the prepared-history build reproduced the executable, patched object, producer library, and small-input library byte for byte. The rebuilt worker reproduced all 93 streams.

```sh
python3 -B replay.py "$mech_replay_output" \
  --variant copied \
  --base-artifact "$mech_frozen_parser_build" \
  --fixture-runtime "$mech_fixture_runtime" \
  --allocator "$mech_allocator"
```

[Frozen input build](../retained-match-search/README.md) · [Rebuild sources and kernels](rebuild-inputs.tar.gz) · [Replayed hashes](replay-verified-build.json) · [Replayed stream checks](replay-verified-streams.json)
