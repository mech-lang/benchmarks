# Level 6 indexed candidate filters on the M1

The frozen baseline won 65 of 81 fixtures in both timing orders in its
full run. Its 81 compressed streams passed the size requirement, with
74 byte-identical to libdeflate and seven smaller. Every build that ran
in this round independently decoded all 81 streams and reproduced the
baseline output and destination prefixes.
[Baseline results and rebuild](../indexed-search-phases/README.md)

The focused comparisons used 26 inputs. These included all 16 losses
from the frozen baseline's full run and the close 8 KiB case. Each
traversal warmed up the three workers and used three cycles of all six
actor orders. The full comparison covers all 81 fixtures. Silesia
remains the holdout.
[Per-fixture timings](summary.json) · [All timing blocks and verification records](observations.json.gz)

## Candidate comparisons

The model reproduced the decoded tokens on five larger text inputs.
On the 1 MiB fixture it counted 3,186,652 predecessor visits,
3,055,442 ending-word reads and 253,380 candidate prefix reads.
The one-bit tags reduced modeled prefix reads to 11,397. They use the
fact that the original hash and the low halfword determine the complete
four-byte key. Both tag builds increased paired runtime.
[Token replay](diagnostic/indexed-tag-work.py) · [Prefix and edge tags](prepare-indexed-tagged-keys.py)

Caching two or four bytes after the prefix reduced modeled ending
reads on the 1 MiB fixture to 897,957 or 303,680. The native
comparisons on the same fixture took 2.014× and 1.980× libdeflate time.
The ranked six-byte filter skipped 42.65% of modeled visits there,
while charging the original rank against the search depth. Its native
build took 2.353× libdeflate time. The generated index phase grew from
2,112 to 3,788 bytes. Index construction accounted for 544 of 1,530
main-thread samples with the ranked index, compared with 218 of 1,536
in the frozen baseline profile.
[Cached suffix](prepare-indexed-cached-suffix.py) · [Ranked suffix](prepare-indexed-ranked-suffix.py) · [Raw profiles](observations.json.gz)

The explicit read windows and the compiler's alternate phase settings
increased paired runtime. Packing the distance and attempt count in
one word also increased paired runtime. Carrying the predecessor
address alongside that word reduced the slowdown.
[Read-window source](prepare-indexed-window-proofs.py) · [Packed traversal](prepare-indexed-packed-walk.py)

The grouped-store and cached-distance build computes four head
updates in order and writes their index entries together. It reuses
the distance slot computed during tallying when it writes the match.
It took 2.05% less paired time across the 16 prior losses in the full
comparison. The 1 MiB fixture went from 1.312× to 1.288× libdeflate
time. The build won 64 fixtures in each order. It took 2.54% more
time than libdeflate at 8 KiB forward and 2.43% more in reverse.
The baseline won 65 in each order in the same comparison.
[Index source](prepare-indexed-phase-walk.py) · [Writer source](prepare-indexed-writer.py)

The medium match-record change retained those larger-input improvements.
In its own full run it took 2.64% less paired time across the 16 prior
losses, with 1 MiB at 1.281× libdeflate time. Both Mech builds won
64 forward and 65 in reverse. Both lost the same 8 KiB fixture in the
forward traversal, so the selected build remains the frozen baseline.
The faster large-input candidate retains a reproducible artifact for
further testing. Its replay reproduced the object, the linked worker,
and all 81 verified streams.
[Medium match source](prepare-medium-match-admission.py) · [Candidate bytecode](indexed-medium-width.mecb.gz)

## Build evidence

[Pinned build identities](build-pins.json) · [Baseline compiler settings](compiler.mcfg) · [All trial sources](trial-sources.json.gz)
