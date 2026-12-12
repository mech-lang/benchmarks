# Level 12 historical timing and checked cursor trials

The comparison uses the pinned original Level 12 worker, the current public C11 archive and pinned libdeflate on the M1. It covers 11 selected fixtures, with 200 ms of warmup per actor, every actor order and both traversal directions. Mech's frozen outputs and independent inflation passed. The earlier worker won eight fixtures in both traversals. The archive won seven. [Forward observations](level12-previous-worker-forward.jsonl.gz) · [Reverse observations](level12-previous-worker-reverse.jsonl.gz) · [Binary pins](level12-previous-worker-pins.json)

| Fixture | Traversal | Earlier worker µs | Current archive µs | libdeflate µs |
| --- | --- | ---: | ---: | ---: |
| prefix-natural-1024 | forward | 61.04 | 61.53 | 58.90 |
| prefix-natural-1024 | reverse | 57.96 | 61.46 | 58.70 |
| reymont-prefix-1024 | forward | 64.04 | 62.83 | 60.67 |
| reymont-prefix-1024 | reverse | 58.14 | 61.91 | 58.85 |
| prefix-random-4096 | forward | 73.21 | 71.10 | 74.02 |
| prefix-random-4096 | reverse | 67.73 | 72.65 | 73.58 |
| random-32769 | forward | 490.50 | 512.63 | 520.90 |
| random-32769 | reverse | 484.00 | 510.81 | 520.50 |
| prefix-random-33027 | forward | 495.58 | 519.29 | 525.85 |
| prefix-random-33027 | reverse | 498.79 | 526.04 | 528.12 |

The earlier worker gains about 24–27 µs on the random 33,027-byte fixture. The two 1 KiB natural cases use identical input bytes. The earlier worker split each comparison with libdeflate across the two traversals. The current archive lost both cases in both traversals.

## Checked Level 12 paired cursors

The two-literal group derives both addresses from a single countdown. Its scalar exit reconstructs the earlier cache and output cursors. The checked compiler admitted the same loads and writes. The supplementary register profile retains the previous weights across matched blocks. A shared scalar entry reconstructs the cursors, and the layout transfers 54 of 63 native block heads. [Compiler change](level12-paired-cursors.patch.gz) · [Register correspondence](level12-register-mapping.json) · [Layout correspondence](level12-layout-mapping.json) · [C11 consumer](level12-paired-cursors-c11.txt)

The rebound build and the public archive each won seven of the 11 fixtures in both orders. The natural 1 KiB fixtures remained slower. In the three-file Silesia screen, the archive took 343.946 ms on x-ray and the candidate took 353.869 ms versus 345.114 ms for its paired libdeflate. Both builds won on mr and sao. [Batched forward](level12-paired-cursors-forward.jsonl.gz) · [Batched reverse](level12-paired-cursors-reverse.jsonl.gz) · [Unweighted comparison](level12-unweighted-comparison.json.gz) · [Rebound Silesia screen](level12-rebound-controls.json.gz)

## Checked Level 6 predecessor reads

The flag-branch diagnostic changed two short-circuit branches in the generated indexed seek. It preserved the register values and exact targets. It lost the natural 1 MiB input in both orders at 1.0067× and 1.0031× libdeflate. The parallel word comparison evaluated both guarded reads before branching. It emitted matching streams and passed the C11 consumer. It lost that input at 1.0351× and 1.0492×. [Flag diagnostic](level6-flag-branch-observations.json.gz) · [Parallel reads](level6-parallel-words-observations.json.gz)

The prefix-first ordering measured 1.0555× and 1.0720× libdeflate on the same input in its two traversals. [Prefix-first timings](level6-prefix-first-observations.json.gz)
