# Reconstructing the two sliding history tables on Apple M1

The [release compiler](https://github.com/mech-lang/mech/commit/ee8883adc0e1e64a71891fb8666741aa0d88e969) checks what the producer needs in addition to ordinary serial bounds. The check starts with the two seeded buckets and follows both chains of table updates. It verifies the byte positions of each key, paired hash expressions, the two independent previous heads and the saturating subtraction at a 32 KiB boundary. Each fill must read from the same input port. If any check fails, the extra proof is omitted.

The [preceding worker replay](../checked-complete-writers/README.md) exercised a compiler-generated fill on three workers. These source checks concern the history operation. They do not activate parallel dispatch or certify the search answers and token groups.

## Original encoder

The [additional source facts](proof.json) cover the following three 16 KiB fills. Each contains a four-position path and a scalar tail. Together they account for 15 insertions and 90 distinct head and link operations. The identifiers below come from the report. The compiler derives the matches from operations and data flow.

| Fill loop | Group header | Rebase finish | Input port | Grouped positions |
| ---: | ---: | ---: | ---: | ---: |
| 277 | 25727 | 25700 | 0 | 4 |
| 294 | 28290 | 28263 | 0 | 4 |
| 310 | 31053 | 31026 | 0 | 4 |

A [read-only comparison of the packaged Level 6 object](bodies.json) located each selected symbol using the certified header. Each pair of 2,944-byte aligned spans differs at 64 immediate loads. In every case the register and operation match, and each immediate moves by exactly the difference between the two source headers. These observations support sharing the history operation while retaining the correct failure location. The compiler does not use an object hash or this comparison to authorize an optimization.

Both [Level 6](forms/level6/results.json) and [Level 12](forms/level12/results.json) matched their earlier bytecode, diagnostic object bytes and selected resource reports. Original and independently decoded forms also matched each other. The [comparison](build/check-epoch-selection.py) checks the entire previous admission inventory after extracting only the new history field. All 218 [focused checks](tests) passed.

This is a compiler proof change. The [combined package and its one-pass timings](../checked-complete-writers/README.md) remain associated with the preceding compiler. No new package or timing sample is attributed to this revision. See the [recorded identities](identities.json).

## Separate worker replay

The [per-call scheduler](worker/windows.rs) replaces timed polling with notification when the reader moves forward or closes. Its admission now reserves 28,312,320 bytes for rows and pages plus 196,608 bytes for three requested 64 KiB thread stacks. That reservation does not establish the measured stack high-water mark or the operating system cost of creating a thread. The diagnostic checks one byte below the combined reservation, exact admission, early return, simultaneous callers and release.

The updated scheduler used the same generated fill and restored scan as the preceding worker replay. All [12,906 pages](worker/all-pages.log) and the [independent reader results](worker/decisions.log) matched. The [raw page log](worker/scheduler-raw.log) also includes an operating system warning from a declined attempt to lower scheduling priority. Only that warning line was removed for the page comparison. This replay has no timing claim.

Run the [worker script](worker/replay.sh) from the worker directory with the compiler checkout, the historical source archive, the Silesia directory and a fresh absolute output path, in that order. It verifies the hashes of the previous worker inputs before rebuilding.

## Altered sources

The [negative cases](build/check-epoch-variants.py) each change one expression in an independent temporary copy. Each case must retain its ordinary three-fill history evidence. A failed compilation by itself is insufficient. [Individual results](variants.json) retain the exact status and hashes.

| Change | Extra history proof | Serial object | Report |
| --- | --- | --- | --- |
| Subtract 32,767 on rebase | Absent | Emitted | [Report](negative/epoch-map/report.json.gz) |
| Shift the second key by nine bits | Absent | Emitted | [Report](negative/packed-key/report.json.gz) |
| Move the second initial bucket | Absent | Emitted | [Report](negative/seed-slot/report.json.gz) |
| Drop the low bit of the three-byte key | Absent | Emitted | [Report](negative/short-key/report.json.gz) |
| Use the other previous head for the short distance | Absent | Emitted | [Report](negative/short-link/report.json.gz) |

## Replay

Run the following from this directory with the preceding evidence present. The first command checks the recorded files. The second compares the two recorded Level 6 forms to their predecessor and writes a separate proof file.

```sh
shasum -a 256 -c files.sha256
python3 -B build/check-epoch-selection.py forms/level6 ../checked-complete-writers/forms/level6 "$OUT/proof.json"
cmp proof.json "$OUT/proof.json"
```

To compare the AArch64 functions, extract the preceding combined package and set PACKAGE to the unpacked mechdeflate directory.

```sh
python3 -B build/check-epoch-bodies.py "$PACKAGE" proof.json "$OUT/bodies.json"
cmp bodies.json "$OUT/bodies.json"
```

The [source command](forms/level6/source.command.gz), [decoded command](forms/level6/decoded/command.gz), [link recipe](build/link-frontier.py) and [compiler catalog](build/build.jsonl.gz) retain the observed build paths. To repeat the altered-source checks on a fresh checkout, use the same release build and prepared source as the previous archive, link the file-form harness with this revision, then run the [source harness](build/build-probe.py) for Level 6. Pass its fresh directory containing level6.command to the script below. Use the same absolute paths for the compiler configuration and limits.

```sh
python3 -B build/check-epoch-variants.py "$FRESH_TRIAL"
```
