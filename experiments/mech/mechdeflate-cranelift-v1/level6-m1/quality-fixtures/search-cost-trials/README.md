# Level 6 parser and writer trials on the M1

The incumbent and joined-writer builds each won **63 of 81 fixtures in
both timing orders**. They won the same cases, with 18 timing losses
remaining. Independent inflation reproduced all 81 inputs and verified
the destination prefixes. The two builds produced the same streams.
Seventy-four were byte-identical to libdeflate and seven were smaller,
totaling 2,555,263 bytes versus 2,555,922 bytes for libdeflate.

Joining a literal group and the following match into a single write
when their bit widths fit reduced the geometric mean of Mech time on
the 18 losses by 0.49%. On the 1 MiB text case it reduced Mech time
from 1.746× to 1.734× libdeflate time. The 4 KiB case went from 1.623×
to 1.634×. The full run measured both builds against libdeflate in each
traversal with separate warmups and three cycles of all six actor orders.
[Full results](summary.json) · [Raw observations](observations.json.gz)

## Parse and tally

The first diagnostic build stops after parsing and tallying symbols.
The second also prepares the codebooks. Each build returns a checksum,
which adds work and changes the layout of the generated code. The ratios
compare complete diagnostic runtimes with the complete encoders.

| Natural text fixture | Parse and tally as share of full Mech time | Parse and tally over full libdeflate time | Through codebook preparation as share of full Mech time |
| --- | ---: | ---: | ---: |
| 4 KiB | 84.7% | 1.366× | 95.6% |
| 8 KiB | 88.1% | 1.636× | 94.4% |
| 32 KiB | 89.2% | 1.709× | 93.7% |
| 1 MiB | 93.4% | 1.614× | 95.3% |

[Diagnostic build](prepare-stage-probe.py) · [Timing helper](measure-encoder-boundaries.py)

## Search trials

Eight variants reproduced all 81 incumbent streams. Packed recency
queues and reusing verified input prefixes increased runtime on the
target text cases. Smaller head tables preserved the original hash
keys with collision resolution. Both sizes increased the paired time
at 4 KiB and 8 KiB. The archive includes the 135-case generated checks
for the medium queues, head tables and joined writer, plus 57 sliding
boundary checks for each of four variants.

Three parsers that inspect fewer recent candidates passed all 81 size
checks and produced 2,555,259 bytes each. The pending-match variant
lets a later match shorten or replace an earlier pending match by
extending backward. It produced 1,000 bytes versus libdeflate’s 1,002
at 4 KiB, and 2,371 versus 2,373 at 8 KiB. It took 2.424× and 2.518×
libdeflate’s time in those focused comparisons.
[Pending-match model](diagnostic/repair-pending-matches.py) · [Recent-candidate model](diagnostic/long-recent-planning.py) · [Trial sources](trial-sources.json.gz)

## Replay

The joined-writer and pending-match bytecode replays rebuilt their
native objects and linked workers byte for byte, then reproduced all
81 fixture streams. The pending-match build also matched its replay on
135 independently inflated inputs. Silesia remains the holdout.
[Build identities](build-pins.json) · [Build and linker recipe](../medium-block-trials/README.md) · [Compiler settings](compiler.mcfg)

[Joined-writer source](joined-match-writer.mec.gz) · [Joined-writer bytecode](joined-match-writer.mecb.gz) · [Pending-match source](medium-pending-repair.mec.gz) · [Pending-match bytecode](medium-pending-repair.mecb.gz)
