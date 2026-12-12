# MechDeflate public archive timing on Apple M1

The public C11 archive is identified by SHA-256 `bdbacb59f7973ea2adbb1047d372aa06a9795f08caa15973fd7bad0a8534d1e1`. The observations below use the published archive or a C11 diagnostic link that substitutes one checked encoder object. Independent inflation and frozen stream checks covered every timed case. [Published archive and full direct timing](../short-input-cache/package) · [Identities](identities.json)

## Batched fixtures

The Level 6 passes reused the archived fixture harness with one cycle of all actor orders in each traversal direction. The Level 12 pass reused the public and pinned reference workers with their 200 ms warmup. It took two timed blocks in each direction and swapped the actor order between blocks. Each Level 12 block used 64 calls through 1 KiB and one call for larger inputs. A win in both directions requires a time ratio below one in both traversals.

| Level | Build | Forward | Reverse | Both |
| --- | --- | ---: | ---: | ---: |
| 6 | Public archive | 78/81 | 79/81 | 77/81 |
| 12 | Public archive | 75/81 | 74/81 | 70/81 |

[Level 6 timings and streams](level6-batched-archive.json.gz) · [Level 12 forward](level12-batched-forward.jsonl.gz) · [Level 12 reverse](level12-batched-reverse.jsonl.gz) · [Level 12 summary](level12-batched-summary.json) · [Level 12 replay](batched-level12.py)

The archived Level 6 winner and the public archive took approximately 12.3 µs per call on both labels for the same 1 KiB input, with libdeflate at 12.9–13.2 µs. Both Mech builds won all four cases in that batched comparison. The separate single-call screen still showed losses on both 1 KiB labels. Level 12 `random-1024` took 22.0–22.3 µs in the batched pass and beat libdeflate in both directions. Its natural 1 KiB labels took 60.9–61.8 µs and lost by 3.4–5.4%. [Matched Level 6 comparison](level6-old-worker-and-archive.json.gz) · [Level 6 single calls](level6-grouped-seek.json.gz)

## Checked trials

The Level 6 address and owner-count object from the earlier round won 79/81 in both batched orders, against 78/81 for the public archive in that same run. The remaining losses were 1.01012× on the forward 1 MiB natural prefix and 1.00207× on the reverse 65,537-byte natural prefix. All 81 streams matched the frozen outputs. Both Mech builds won 12/12 Silesia files in the earlier matched comparison. [Batched observations](level6-batched-address-and-owner-counts.json.gz) · [Earlier object and Silesia trial](../level6-address-and-owner-trials)

The two-position short Level 6 seek groups consecutive literals when both three-byte buckets are distinct and empty. It preserves the dictionary write order. The checked C11 link won three of eight selected fixtures, up from two in the matched control. Both 1 KiB natural labels remained slower than libdeflate. All eight streams matched their frozen outputs. [Patch](grouped-seek.patch.gz) · [Observations](level6-grouped-seek.json.gz) · [C11 consumer](grouped-seek-consumer.txt)

The Level 12 trial enables the same AArch64 address lowering already tested on Level 6. In its full single-call fixture comparison the candidate won 77/81, versus 76/81 for the archive. The three-file Silesia screen had both builds at 3/3. The candidate won all four `x-ray` pairs at a median of 344.101 ms versus 345.261 ms for libdeflate. [Full fixture observations](level12-scaled-fixtures.json.gz) · [Short and Silesia screen](level12-scaled-short-and-silesia.json.gz) · [Compiler configuration](level12.mcfg) · [C11 consumer](level12-scaled-addresses-consumer.txt)

## Match-seeking samples

The sampled public Level 6 archive spent 523 of 686 encoder samples in the indexed seek phase on the 1 MiB prefix and 508 of 631 in the medium seek phase on the 65,537-byte prefix. The address and owner-count candidate showed the same concentration. Direct earlier-position reads in both paths exposed missing source proofs for windows in the predecessor walks. [Indexed sample](sample-archive-prefix-natural-1048576.txt.gz) · [Medium sample](sample-archive-prefix-natural-65537.txt.gz) · [Initial admission receipt](earlier-candidate-windows-admission.json)

The allocator microprobe compared zeroed backings in isolation. At 512 KiB and 1,024 random touches, the median was 9.08 µs for the archive allocator, 9.60 µs for system `calloc`, and 65.10 µs for a fresh mapping. [Microprobe source](zero-backing.c) · [All samples](zero-backing-observations.txt.gz)
