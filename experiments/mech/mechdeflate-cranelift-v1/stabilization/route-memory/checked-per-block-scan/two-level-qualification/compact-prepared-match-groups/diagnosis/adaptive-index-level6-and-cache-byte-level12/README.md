# Two-worker Level 6 index on medium inputs

The Apple M1 diagnostic compares the published four-worker program with the indexed route enabled
from 128 KiB. Inputs from 128 KiB to 256 KiB use the caller and one worker.
The larger indexed inputs use the caller and three workers. The new program still checks
57,568 bytes of native stack and retains the original serial index on a failed launch.

All eight focused fixtures matched the frozen output and inflated independently.
The two-order ratios are geometric means of paired times relative to libdeflate.

| Fixture | Earlier forward | Candidate forward | Earlier reverse | Candidate reverse |
| --- | ---: | ---: | ---: | ---: |
| Natural 128 KiB | 1.0067× | 0.9911× | 1.0114× | 0.9781× |
| Natural 64 KiB | 0.9753× | 1.0051× | 0.9824× | 0.9810× |

The worker probe found one spawn at 128 KiB, three at 256 KiB and 1 MiB, and zero at 64 KiB.
The 128 KiB stream also matched when the worker spawn failed. The full standard build is the
next verification step for these timing results. [Forward](forward.json) · [Reverse](reverse.json) ·
[Worker probe](worker-activation.json) · [Compiler witness](selected-proof.json) · [Source patch](adaptive-workers.patch.gz)

## Level 12 cached literal

The backward cost scan reads an eight-bit literal from a packed cache header. Expressing that width
directly changed the cost phase from 294 to 285 lowered blocks and invalidated its saved register
weights. Compiling without that cost profile reached a selected indexed read whose proof refused the
new machine path. The trial ended at admission. [Profile refusal](level12-profile-refusal.log) ·
[Selected read refusal](level12-selected-read-refusal.log)
