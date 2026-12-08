# Level 6 match-search work on the closest Silesia files

The earlier address-preserving history fill put dickens, xml, and
webster closest to libdeflate. The saved instruction samples of
the earlier parser assign 27.3%, 19.0%, and 18.3% of these files'
samples to the five original suffix walks. Most of those samples
are in the first two compiled searches.

The direct suffix variants keep the checked path for boundary
positions. For interior candidates they prove the readable range
on entry and compare the two four-byte keys in a simple loop.
The combined search applies the wider guard to its candidate
check and extension. For match floors through seven, the original
prefix and suffix tests overlap or touch. One eight-byte comparison
tests their union. The fallback handles inputs outside the guard.

The two emitted combined-search witnesses agreed with the original
search on 605 admitted cases each, covering 2,308 candidate visits
and 473 length extensions. Both correctly routed 95 guard failures.
All four timed workers independently inflated the 81 fixture streams
and the 12 Silesia streams and reproduced their bytes and prefixes.

## Three-file screen

All six actor orders ran in each traversal. The table averages the
forward and reverse sums of the file medians in seconds.

| Build | Candidate | Paired Mech | libdeflate | Time change vs paired Mech |
| --- | ---: | ---: | ---: | ---: |
| Direct suffix walk with early predecessor read | 0.720020 | 0.717011 | 0.598988 | +0.42% |
| Direct suffix walk with deferred predecessor read | 0.768855 | 0.759984 | 0.636060 | +1.17% |
| Combined candidate check and match extension | 0.971721 | 0.995965 | 0.835770 | -2.43% |
| Combined search with packed visit state | 0.827281 | 0.791499 | 0.654454 | +4.52% |

[Earlier sample attribution](prior-suffix-samples.json) · [Search witness](fused-witness.json)
· [Packed counter witness](packed-witness.json) · [Raw checks and timing blocks](observations.json.gz)

## Full combined-search comparison

The combined search used 4.16% less time than its
paired Mech control over Silesia. It preserved all 12 libdeflate
streams at 67,509,984 compressed bytes. It won 0/12 Silesia timings
in each direction.

| Traversal | Candidate seconds | Paired Mech seconds | libdeflate seconds | Candidate / libdeflate |
| --- | ---: | ---: | ---: | ---: |
| Forward | 2.622006 | 2.751313 | 2.094145 | 1.252× |
| Reverse | 2.567957 | 2.664014 | 2.045110 | 1.256× |
| Pooled | 2.594982 | 2.707664 | 2.069628 | 1.254× |

The focused files average the forward and reverse medians in
milliseconds.

| File | Paired Mech | Candidate | libdeflate | Candidate / libdeflate | Time change vs paired Mech |
| --- | ---: | ---: | ---: | ---: | ---: |
| dickens | 190.479 | 186.745 | 162.875 | 1.147× | -1.96% |
| xml | 38.360 | 36.294 | 31.460 | 1.154× | -5.38% |
| webster | 542.873 | 519.412 | 452.816 | 1.147× | -4.32% |

The candidate won 76/81 fixtures forward and
78/81 in reverse. Paired Mech won 80/81
and 77/81 in the same session. Both preserved
the 74 byte-identical fixture streams and seven smaller streams.
The qualified absolute benchmark remains 2.562055 s.

The replay regenerated the combined search, linked the exact
timed worker, and verified all 169 previous Mech text addresses.

[All full results and fixture margins](summary.json) · [Complete observations](observations.json.gz)
· [Build inputs](native-inputs.tar.gz) · [Replay command](replay.py)
· [Replay hashes](replay-hashes.json) · [Prior comparison](../guarded-history-fill/README.md)
