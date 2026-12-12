# Level 6 medium-input regression and Level 12 short-input samples

The M1 comparison put the archived Level 6 winning worker, the current C11 archive, the checked indexed-address and owner-count candidate, and pinned libdeflate in the same counterbalanced harness. The writer trial replaced the historical actor with a new checked C11 writer candidate. Each pass used every actor order for each selected case, with warmup and both traversal directions. All actors independently inflated every measured stream and matched their frozen byte counts and hashes. [Earlier worker observations](historical-level6-observations.json.gz) · [Writer observations](writer-level6-observations.json.gz) · [Prior full-suite evidence](../README.md)

## Natural 1 MiB case

Times are median milliseconds per call within each traversal.

| Comparison | Traversal | Earlier worker or writer | Current archive | Indexed candidate | libdeflate |
| --- | --- | ---: | ---: | ---: | ---: |
| Earlier worker comparison | forward | 12.670 | 12.950 | 12.928 | 12.823 |
| Earlier worker comparison | reverse | 12.595 | 12.944 | 12.954 | 12.824 |
| Writer shift comparison | forward | 13.002 | 12.982 | 12.919 | 12.839 |
| Writer shift comparison | reverse | 13.018 | 12.982 | 12.950 | 12.849 |

The earlier worker beat libdeflate on all five cases in both traversals. On the 1 MiB input it took 0.28 to 0.35 ms less than the current archive. The current archive and the indexed candidate both lost this case in both traversals. Samples concentrated in the matcher for both the worker and the archive. The older worker had 52 samples in its generated entry outside the matcher, compared with 89 in the archive. Both runs sampled a writer loop that packs literals and match tokens into the output word. These sample counts describe the observed locations. [Earlier worker sample](level6-historical-1m.sample.gz) · [Archive sample](level6-archive-1m.sample.gz) · [Match-phase instructions](level6-instruction-counts.json)

The writer candidate used the equivalent negative bit count for a wrapping shift. The admission recognized a complement divisible by 64 while retaining the output-span and append checks. The candidate won the 128 KiB natural input in both traversals and lost the 1 MiB natural input by 1.13% and 1.28%. The consumer retained its work and backing boundaries and passed denial and retry. [Source and proof patch](writer-shift.patch.gz) · [C11 checks](writer-c11-checks.txt) · [Compiler report](writer-compiler-report.json.gz)

## Level 12 short inputs

The public C11 archive spent 223 of 664 native samples in cost selection on the natural 1 KiB prefix. The checked match finder had 106 samples on that case and 227 on the random 4 KiB prefix. The random 32,769-byte case had 442 match-finder samples. These cases exercise different parts of the public encoder. [Natural 1 KiB](level12-archive-prefix-natural-1024.sample.gz) · [Random 4 KiB](level12-archive-prefix-random-4096.sample.gz) · [Random 32 KiB](level12-archive-random-32769.sample.gz)

The two Level 6 settings for register caching and defaulted reads emitted exactly the existing indexed candidate. The Level 12 spill setting emitted the archive's existing program object. Applying the register cache directly to the composed cost phase also emitted the same object with the saved block layout. The simultaneous disassembly and packed-layout request was refused. [Object identities](identities.json) · [Composed phase diagnostic patch](composed-spill.patch.gz) · [Layout refusal](composed-spill-with-disassembly-refusal.txt.gz)
