# Level 6 full-match search with proven short-input reads

The initial search sends a full eight-byte match directly to extension.
The short numeric phase uses the existing length bounds for eight reads
whose byte-at-a-time fallbacks already use the same contiguous addresses.
The proof follows every in-bounds fallback path and checks that its loads,
byte order, and outgoing arguments agree with the corresponding word read.
The checked fallback continues to handle out-of-bounds positions.

The emitted short phase is 8,288 bytes, down from 8,600 in the original
worker and 8,412 in the previous short-input trial. The linked proof checked
all 899 symbol addresses and every machine-code byte outside the short
phase. The combined object and worker were rebuilt byte for byte from the
saved inputs.

## M1 results

| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 2.211868 s | 2.225926 s | 2.018623 s | 81/81 | 4/12 |
| Reverse | 2.215003 s | 2.225440 s | 2.017880 s | 81/81 | 2/12 |
| Pooled | 2.213436 s | 2.225683 s | 2.018251 s | 81/81 in both | 2/12 in both |

Reymont and xml won in both directions. Dickens and webster won forward.
The 8 KiB fixture ran at 0.94344× and 0.88245× libdeflate time. The 74
identical and seven smaller fixture streams were preserved. Independent
inflation and destination-prefix checks passed for all 93 inputs. The
12 Silesia streams matched libdeflate at 67,509,984 bytes.

The new build saved 12.25 ms against paired Mech. All three workers used
more absolute time than in the qualification run. The best qualified
pooled time remains 2.070723 s, with a 1.068877 s target.

Each absolute file time averages the two traversal medians. The directional
ratios are geometric means of the paired actor-order blocks.

| File | Mech | Paired Mech | libdeflate | Mech / libdeflate forward | Mech / libdeflate reverse |
| --- | ---: | ---: | ---: | ---: | ---: |
| xml | 30.330 ms | 30.565 ms | 31.331 ms | 0.96889× | 0.96640× |
| reymont | 86.668 ms | 88.028 ms | 87.129 ms | 0.98979× | 0.99149× |
| dickens | 151.537 ms | 152.621 ms | 151.584 ms | 0.99696× | 1.00086× |
| webster | 449.605 ms | 452.438 ms | 448.330 ms | 0.99303× | 1.00560× |
| nci | 165.111 ms | 164.653 ms | 159.714 ms | 1.03305× | 1.03220× |
| samba | 181.184 ms | 182.481 ms | 174.687 ms | 1.03632× | 1.03767× |
| osdb | 92.088 ms | 92.407 ms | 84.669 ms | 1.08693× | 1.08672× |
| sao | 122.805 ms | 123.782 ms | 110.901 ms | 1.10834× | 1.10641× |
| ooffice | 89.865 ms | 90.158 ms | 77.761 ms | 1.15667× | 1.15370× |
| mozilla | 578.887 ms | 581.794 ms | 500.097 ms | 1.15653× | 1.16206× |
| mr | 130.875 ms | 131.459 ms | 107.335 ms | 1.21826× | 1.22008× |
| x-ray | 134.479 ms | 135.296 ms | 84.712 ms | 1.59099× | 1.58793× |

[Full scores and medians](summary.json) · [All measurements and stream checks](observations.json.gz) ·
[Short-input replay](replay.py) · [Short-input inputs and proof](native-inputs.tar.gz) ·
[Exact replay hashes](replay-hashes.json) · [Linked code check](replay-link-check.json) ·
[Writer rebuild and inputs](../short-window-full-match/README.md) ·
[Qualified timing](../match-result-branches/README.md)
