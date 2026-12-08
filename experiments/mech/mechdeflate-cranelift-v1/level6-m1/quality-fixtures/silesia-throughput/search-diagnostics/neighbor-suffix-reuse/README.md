# Level 6 suffix reuse and single-literal writing on Apple M1

The reference census found 44,996,744 of 305,560,222
suffix comparisons (14.73%) that a previously observed mismatch at
the same backward distance can rule out. Of those, 37,566,558
used the same suffix start. The rest used a shifted four-byte window.
The census still performed and checked every comparison. The exact
C cache stores the position of the last mismatching byte with a
distance tag. It checks the input bytes on a cache miss.

The admitted-lookahead Mech variant carries a known live suffix
into the first search when the lazy comparison keeps its original
length floor. A raised floor uses the ordinary search. The
fused-single-literal Mech variant emits a one-byte literal gap
together with its following code in one accumulator update.

All trial workers passed independent inflation and destination-prefix
checks on the 81 fixtures and 12 Silesia files. Both Mech workers
preserved the incumbent's 81 streams, with 74 matching libdeflate
and seven smaller. All Silesia streams matched pinned libdeflate.
[Qualified Mech build](../../window-suffix-monotone/README.md)

The timing screens covered dickens, mozilla, nci, webster, and x-ray.
Each traversal used all six actor orders. The totals average both
sums of per-file medians. The C screens paired with the exact
four-predecessor diagnostic. The Mech screens paired with qualified
Mech. The 4,096-entry C cache was checked for stream correctness.

| Candidate | Candidate time | Paired control | libdeflate | Candidate / libdeflate | Change vs paired control |
| --- | ---: | ---: | ---: | ---: | ---: |
| admitted-lookahead | 1.945444 s | 1.893935 s | 1.248640 s | 1.5581× | +2.72% |
| fused-single-literal | 1.883822 s | 1.897366 s | 1.249079 s | 1.5082× | -0.71% |
| cache-10 | 1.351979 s | 1.091910 s | 1.249917 s | 1.0817× | +23.82% |
| cache-15 | 1.388381 s | 1.092013 s | 1.249731 s | 1.1109× | +27.14% |

## Full fused-writer comparison

The writer won 81/81 fixtures forward and
81/81 in reverse. Silesia took
2.819188 s against 1.872790 s for
libdeflate (1.5053×), with 0/12 and
0/12 timing wins. The 12 streams totaled
67,509,984 bytes and matched libdeflate byte for byte.
The run remains 1.750311 s above the 1.069 s target.
The saved canonical program, compiler settings, and fixture link
inputs rebuilt the native object and worker byte for byte.

[All timing blocks and verification](observations.json.gz) ·
[Timing summary and build pins](summary.json) ·
[Sources, canonical programs, and compiler settings](source.tar.gz)
