# Overlapping string windows in native Mech

The [program](knucleotide.mec) reads a FASTA record, normalizes its letters and builds string histograms over overlapping windows. It uses the public Cranelift compiler with the thin host. The [build policy](stdio.mcfg) grants text input and line output. There is no runtime policy file.

The histogram expression follows the [idiomatic Mech fixture](https://github.com/mech-lang/mech/blob/1b45ed4b58c6b6cb8e83d813b7a16b31a7446952/hosts/gpu/tests/fixtures/native/knucleotide-idiomatic.mec). The program looks counts up in sorted key order and uses a stable descending sort, preserving lexical order for equal counts. It uses direct key membership, per-character matching and separate output lines. The [standalone implementation](../../native-aot/20261222-05/source/knucleotide.mec) uses different source and a different execution path. The comparison between them measures the combined effect of both differences.

## Scaling

Each cell is the median of four complete processes in seconds. Each row uses an identical FASTA input for all measured variants. The [raw observations](scaling.json) include launch order, peak resident memory and output hashes. The initial version was measured only at the smaller input.

| Bases in the selected record | [Initial window support](https://github.com/mech-lang/mech/commit/5e0144410d96767cf7b225428c28673f86156f91) | [Reuse checked lengths](https://github.com/mech-lang/mech/commit/52bfaecd6c8cb73bbd60c8c898555660f2535a5d) | [Resume line reads](https://github.com/mech-lang/mech/commit/1b45ed4b58c6b6cb8e83d813b7a16b31a7446952) |
| ---: | ---: | ---: | ---: |
| 100,000 | 2.341418 | 0.068271 | 0.031574 |
| 1,000,000 | — | 3.802546 | 0.157730 |

The compiler can reuse the byte offsets of an immutable string when a previously checked grapheme count equals its byte length. Other strings use Unicode segmentation. The line reader retains its position within a text span and discards it when the buffer is edited. Neither optimization depends on the record alphabet, window size or query strings.

## Full input

The input contains 254,166,745 bytes with 125,000,000 bases in the selected record. Each executable ran four times per series, in alternating order on an Apple M3 running on battery power. Timings include process startup, standard input and output, and termination. The standalone partition count is the only launch setting that differs between the two series. The [source and decoded bytecode builds](build.json) produced identical thin executables. All 16 full outputs matched the expected 259 bytes. These diagnostic timings are excluded from rankings.

| Series | Thin host (s) | Standalone (s) | Thin peak RSS (MiB) | Standalone peak RSS (MiB) |
| --- | ---: | ---: | ---: | ---: |
| [Four standalone partitions](full-four.json) | 16.811686 | 0.494550 | 999.1 | 163.9 |
| [Eight standalone partitions](full-eight.json) | 16.684725 | 0.485378 | 999.1 | 194.8 |

The [standalone benchmark configuration](../../native-aot/20261222-06/) uses eight partitions. RSS is the median of each process's peak resident size.

## Reproduction

Use the [thin compiler revision](https://github.com/mech-lang/mech/tree/1b45ed4b58c6b6cb8e83d813b7a16b31a7446952), a populated Cargo cache, the macOS command-line tools and Homebrew GMP on Apple Silicon. Set `MECH` to the absolute path of the compiler checkout. From this directory, build the compiler and check both frontend inputs against the 14 bounded cases.

```sh
(
  cd "$MECH" || exit 1
  export C_INCLUDE_PATH=/opt/homebrew/opt/gmp/include LIBRARY_PATH=/opt/homebrew/opt/gmp/lib
  CARGO_PROFILE_RELEASE_DEBUG=0 CARGO_INCREMENTAL=0 cargo build --offline --release \
    -p mech -p mech-gpu --features cranelift_build,mech-gpu/native-build,system_gmp \
    --bin mech --bin mech-native-source --bin mech-native-f64 --bin mech-native-map
)
python3 verify.py "$MECH"
"$MECH/target/release/mech" build --offline --workspace-root "$MECH" --backend cranelift \
  --host thin --profile release --config stdio.mcfg --name knucleotide -o ./app knucleotide.mec
```

Build [the standalone applications](../../native-aot/20261222-06/) in a separate checkout at their recorded revision. Set `BUILD` to that build directory. Generate the input before measuring. The scaling runs use FASTA arguments 20000 and 200000. For the full run use 25000000.

```sh
"$BUILD/fasta/app" 25000000 > input.fasta
./app < input.fasta > thin.out
MECH_SEQUENCE_PARTITIONS=8 "$BUILD/knucleotide/app" < input.fasta > standalone.out
cmp thin.out standalone.out
shasum -a 256 input.fasta thin.out
```

Verify the input and output hashes against the selected series. Run one process at a time on an otherwise idle machine. Alternate execution order each round and hash output files after each process exits.

## Where the thin host spends time

A separate macOS `sample` profile used the final executable, FASTA argument 6250000 and a 1 ms sampling interval through process exit. The output matched the standalone program. The profile is excluded from wall-time measurements. The table groups the 3,115 samples under the native entry by matching return addresses to call sites in the Cranelift object and its relocations. Counts include time in callees.

| Operation | Samples |
| --- | ---: |
| Update a string histogram across seven window widths | 1,885 |
| Generated code outside host calls | 521 |
| Read, compare and join characters | 478 |
| Measure, replace and gather text | 56 |
| Read lines, count lines, inspect a leading byte or slice a string | 13 |
| Unattributed | 162 |

String histogram updates account for 60.5% of these samples. The standalone implementation uses packed integer keys and partitions of window starts. The thin executable processes string keys sequentially. The two programs preserve the same output on the measured inputs.
