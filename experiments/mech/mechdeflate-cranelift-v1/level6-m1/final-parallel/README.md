# Optimized Level 6 benchmark on Apple M1

The parallel Mech fixture worker won **81/81 fixtures and 12/12 Silesia files** in both traversal orders at 95.07% simultaneous confidence. The worker took **1.146965 s** across Silesia and libdeflate took **1.954614 s**. This is the Level 6 fixture interface. The Level 12 public C11 archive has its own qualification.

All 12 Silesia streams matched byte for byte. Seventy-four fixture streams matched libdeflate and seven were smaller. The recorded output digests and independent raw inflation cover every fixture and Silesia file. [Initial timings, streams, and both traversal intervals](../quality-fixtures/silesia-throughput/search-diagnostics/token-packets/README.md) · [Simultaneous confirmation and every follow-up measurement](../quality-fixtures/silesia-throughput/search-diagnostics/token-packets/joint-confirmation/README.md)

| Silesia file | Mech ms | libdeflate ms | Mech bytes | libdeflate bytes | Higher confidence upper bound |
| --- | ---: | ---: | ---: | ---: | ---: |
| dickens | 73.713 | 147.389 | 3,859,436 | 3,859,436 | 0.59544× |
| mozilla | 299.081 | 484.890 | 18,805,391 | 18,805,391 | 0.73927× |
| mr | 63.969 | 104.165 | 3,648,644 | 3,648,644 | 0.74075× |
| nci | 95.036 | 154.683 | 3,091,741 | 3,091,741 | 0.74598× |
| ooffice | 47.935 | 74.963 | 3,072,378 | 3,072,378 | 0.72027× |
| osdb | 54.524 | 81.692 | 3,660,266 | 3,660,266 | 0.79694× |
| reymont | 41.888 | 84.294 | 1,876,257 | 1,876,257 | 0.59656× |
| samba | 98.516 | 168.943 | 5,337,149 | 5,337,149 | 0.69753× |
| sao | 59.229 | 106.802 | 5,335,405 | 5,335,405 | 0.64242× |
| webster | 229.929 | 434.451 | 12,140,474 | 12,140,474 | 0.63248× |
| x-ray | 64.504 | 81.992 | 5,998,438 | 5,998,438 | 0.93293× |
| xml | 18.641 | 30.351 | 684,405 | 684,405 | 0.75428× |

Times are the per-file medians averaged across traversal orders. Confidence bounds use paired session time ratios.

[Confidence plot for all 12 Silesia files](silesia-confidence.png)

## Build identity and replay

The measured Mech worker SHA-256 is `dde88421743063e96c479c6c8d61d9ffbf16bf6cdb585bcf1322db476206f14c`. Its assembly joins the pinned serial object, generated Cranelift regions and the producer host. The [patch against Mech c36a3306f2ff](compiler-worktree.patch) records the Level 6 development checkout, including files that were uncommitted at capture. The [measured compiler snapshot](../quality-fixtures/silesia-throughput/window-suffix-monotone/README.md) records the frozen source-based emission and its later proof patch. The final benchmark worker also uses the [recorded native rebuild inputs](../quality-fixtures/silesia-throughput/search-diagnostics/token-packets/rebuild-inputs.tar.gz). Libdeflate uses revision `92e6a0db9fa848d742f9eb286c92afc60f2c3dda` and the pinned arm64 encoder and allocation objects. [Configuration and SHA-256 manifest](pins.json) · [Link, actor, and fixture archive](replay-inputs.tar.gz)

Run the replay from this directory with the pinned Silesia files and their manifest. The replay checks all archived inputs, rebuilds the identical native object and executable sections, and compares every compressed stream with the recorded hashes. The linker records local paths in its metadata, so the archive also contains the exact timed executables. Supplying the optional `--time` runs the original 21-session measurement plan after verification.

    python3 -B replay.py /path/to/silesia/corpus-directory /path/to/fresh/output
    python3 -B replay.py /path/to/silesia/corpus-directory /path/to/fresh/timed-output --time

Recompute the published comparison from its recorded timings with `recompute.py` in the [initial result](../quality-fixtures/silesia-throughput/search-diagnostics/token-packets/README.md) and `confirm-joint.py analyze` in the [follow-up result](../quality-fixtures/silesia-throughput/search-diagnostics/token-packets/joint-confirmation/README.md).
