# Level 6 packed short-block pipeline on the M1

The full comparison recorded **63 of 81 timing wins in both
traversals**, up from 61 in the paired baseline. The two new wins
were `reymont-prefix-1024` and `prefix-natural-1024`. All 81
streams independently decoded, preserved their output prefixes, and
matched the baseline Mech streams byte for byte. Seventy-four matched
pinned libdeflate Level 6 and seven were smaller. The totals were
2,555,263 bytes for Mech and 2,555,922 for libdeflate.

| Fixture | Baseline median forward / reverse | Candidate median forward / reverse | libdeflate median forward / reverse | Candidate paired time over libdeflate |
| --- | ---: | ---: | ---: | ---: |
| `reymont-prefix-1024` | 15.49 / 15.50 µs | 12.37 / 12.39 µs | 12.85 / 12.99 µs | 0.9553× |
| `prefix-natural-1024` | 15.55 / 15.49 µs | 12.36 / 12.35 µs | 13.07 / 12.94 µs | 0.9508× |
| `prefix-natural-4096` | 58.92 / 58.98 µs | 58.65 / 58.81 µs | 27.02 / 27.66 µs | 2.145× |
| `prefix-natural-1048576` | 22.27 / 22.24 ms | 22.31 / 22.27 ms | 12.86 / 13.04 ms | 1.723× |

The two 1 KiB cases each produced **466 bytes versus 467**
for libdeflate. They share input bytes and have distinct destination
prefixes. The full comparison used three cycles of all six actor
orders per traversal, with separate warmups. The paired geometric
mean time on the 20 prior losses decreased by 2.27%.
[Full counts, absolute times, and margins](summary.json)
· [All timing blocks, samples, and checked streams](observations.json.gz)

The packed input screen rules out samples confined to the low
128 byte values before allocating a diversity table. The short
parser tallies literals and match symbols as it commits them,
shares a packed read across lookahead probes, and uses a separate
probe for the last few bytes. Huffman construction reads the
active symbols directly from the packed tally. Four counters
share a read, and the existing Huffman builder and bit writer
keep the original code lengths and stream.

The twelve focused trials include the 20 prior losses and six
winning controls. Direct codebook construction brought both
1 KiB cases under libdeflate's time. Grouping the counters made
the margin larger. An alternative that commits a match after a
full input word agrees also passed the focused speed and size
checks. The selected full run used the grouped codebook with the
original lookahead policy. Both builds reproduced the baseline
streams on 32 additional generated short inputs spanning lengths
257 through 2,048.
[Sampling helper](profile-workers.py)
· [Generated-input verifier](verify-generated-inputs.py)
· [Lookahead cost model](diagnostic/short-lookahead-cost.py)

## Replay

Replaying the selected canonical bytecode reproduced the native
object and worker byte for byte. The replayed worker reproduced
and independently decoded all 81 streams. Use the pinned compiler
and linker inputs from the [prior build recipe](../short-encoding-cost-trials/README.md).
Silesia remains reserved for a build that clears the full size and
speed gate.
[Build identities](build-pins.json) · [Saved compiler settings](compiler.mcfg)

```sh
gzip -dc short-admitted-codebook-groups.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
```

[Selected source](short-admitted-codebook-groups.mec.gz)
· [Canonical bytecode](short-admitted-codebook-groups.mecb.gz)
· [All trial sources](trial-sources.json.gz)
