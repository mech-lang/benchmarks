# One allocation replaced eight on a 128-byte call

On 20 of the 81 Level 6 inputs the exact range proof reduced private heap requests. The other 61 inputs and all 81 Level 12 inputs had identical counts. In total, 31 row constructions saved 217 requests and 86,800 cumulative requested bytes. These are counts from one untimed invocation per fixture. All inflated outputs and 162 stream digests passed. The checked [instruction comparison](../fixture-check/check17/instructions.txt) shows an unchanged Level 12 text section and 384 extra bytes of Level 6 text.

The [original trace](before/6-128-biased-dynamic.txt) of the 128-byte biased fixture showed a U32 builder requesting 4, 8, 16, 32, 64, 128, 256 and 512 slots. The [same call after the change](after/6-128-biased-dynamic.txt) requested 320 slots once. The original range determines the final length. The whole invocation went from 27 to 20 allocations, and from 19,829 to 17,029 requested bytes. The 1,024-byte periodic case went from 33 to 26 allocations. The natural 1,024 and 4,096 cases had no savings.

The [4,096-byte natural trace](before/6-prefix-natural-4096.txt) contains a zeroed 262,786-byte U16 allocation out of 297,258 total bytes requested zeroed. The corresponding [1,024-byte trace](before/6-prefix-natural-1024.txt) has a smaller 17,024-byte U16 allocation. These requests identify the largest clears. They do not establish the duration of any individual clear. The Level 6 cases made no requests for fixed transform storage. Level 12 requested 8,320 bytes of transform storage on each 1,024-byte text case and had no replay hits.

[Protocol](PLAN.md) · [All changes](changes.csv) · [Before](before/summary.csv) · [After](after/summary.csv) · [Compiler patch](../fixture-check/check17/changes.patch)
