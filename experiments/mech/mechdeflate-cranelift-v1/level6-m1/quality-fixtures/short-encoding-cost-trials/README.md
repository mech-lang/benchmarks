# Level 6 short match pricing on the M1

The selected build recorded **61 of 81 speed wins** in both traversals,
with the same 20 timing losses as the paired baseline. Its 81 streams
preserved the output prefixes and independently decoded to the original
inputs. Of those streams, 74 were byte-identical to pinned libdeflate
Level 6 and seven were smaller. The measured totals were 2,555,263 bytes
for Mech and 2,555,922 bytes for libdeflate.

| Fixture | Baseline median forward / reverse | Candidate median forward / reverse | libdeflate median forward / reverse | Candidate time over libdeflate |
| --- | ---: | ---: | ---: | ---: |
| `reymont-prefix-1024` | 17.13 / 17.12 µs | 15.53 / 15.59 µs | 13.15 / 13.08 µs | 1.195× |
| `prefix-natural-1024` | 17.10 / 17.16 µs | 15.50 / 15.49 µs | 12.83 / 13.08 µs | 1.193× |
| `prefix-natural-4096` | 58.64 / 58.43 µs | 58.70 / 58.85 µs | 26.94 / 26.53 µs | 2.197× |
| `prefix-natural-1048576` | 22.22 / 22.24 ms | 22.18 / 22.16 ms | 12.88 / 12.93 ms | 1.721× |

Both 1 KiB cases encoded to **466 bytes**, down from 467 in the paired
baseline and 468 in the [previous five-byte trial](../fixed-window-trials/README.md).
The two cases share input bytes and exercise distinct destination
prefixes. The new parser also produced six bytes on `320-overlap`,
versus seven for libdeflate. The other 78 candidate stream hashes
matched the paired baseline.

The model accounted for literal and match code lengths, extra bits, and
the compressed code-length header. The selected parser estimates the
bits saved by a match using size-bounded length prices and distance
extra bits. It looks ahead after a positive match, checks the first
three bytes before extending a candidate, and writes literal and
distance codewords into one buffer. Its dictionary refill extracts
four consecutive five-byte keys from a single packed read and preserves
the order of the original writes. Omitting writes in the model produced
different 467-byte streams on the 1 KiB cases, which require identical
streams at that size.

The 13 focused trials cover the 20 prior losses and six winning
controls. The two full comparisons each record three cycles of all six
actor orders per traversal. The first full candidate took about 1.208×
libdeflate's time on the 1 KiB cases. Grouping the dictionary writes
reduced that to about 1.194× in the paired retest. The paired geometric
mean time on the 20 prior losses decreased by 1.15% from the baseline.
Silesia remains the separate holdout.
[Full fixture results](summary.json) · [Focused times](screen-summary.json)
· [Raw blocks and checked stream hashes](observations.json.gz)
· [Bit cost model](diagnostic/short-encoding-cost.py)
· [Dictionary refill model](diagnostic/short-match-refill.py)

## Replay

Replay from saved canonical bytecode reproduced the native object and
worker byte for byte. The rebuilt worker reproduced all 81 streams and
passed independent decoding. Use the [paired baseline's compiler and
linking recipe](../fixed-window-trials/README.md) with these artifacts.
[Build identities](build-pins.json) · [Saved profile](compiler.mcfg)

```sh
gzip -dc short-cost-grouped-refill.mecb.gz > program.mecb
mech --no-config build program.mecb --backend cranelift \
  --emit compact-artifact --compiler-config compiler.mcfg --out artifact
```

[Selected source](short-cost-grouped-refill.mec.gz) ·
[Canonical bytecode](short-cost-grouped-refill.mecb.gz) ·
[First full candidate bytecode](short-cost-prefix.mecb.gz) ·
[All trial sources](trial-sources.json.gz)
