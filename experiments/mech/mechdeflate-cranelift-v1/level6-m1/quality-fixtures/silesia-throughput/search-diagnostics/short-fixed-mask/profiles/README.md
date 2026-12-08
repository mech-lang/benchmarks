# Checking Level 6 instruction sampling on nci, samba, and mozilla

Both profilers used the qualified fixed-mask native object and
reproduced the same streams. The recorded machine text identifies the
same parser instructions. One sampler captured signal-context PCs from
the CPU timer. The other captured encoder-thread state at intervals
from a separate thread in the same process.

| File | Timer samples in direct appends | Thread samples in direct appends | Thread samples in match search | Thread samples in history refill |
| --- | ---: | ---: | ---: | ---: |
| nci | 71.7% | 0.0% | 40.5% | 17.4% |
| samba | 64.5% | 0.1% | 30.1% | 11.2% |
| mozilla | 62.7% | 0.1% | 25.2% | 9.3% |

Every timer sample attributed to the four direct-append blocks landed
on a store instruction. The independent capture disagrees with that
concentration despite matching the encoder code. The sample counts
support examining the search and surrounding parser paths. Paired
runtime remains the measure for accepting an optimization.

[Per-file sampling counts](comparison.json) · [Timer results](timer.json.gz) ·
[Timer inputs and raw samples](timer-inputs.tar.gz) ·
[Thread-state results](thread-state.json.gz) ·
[Thread-state inputs and raw samples](thread-state-inputs.tar.gz) ·
[Qualified timing](../README.md)
