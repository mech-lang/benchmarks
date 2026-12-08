# Level 6 tagged gaps and position lists on Apple M1

The C packet variants store relative predecessor gaps and use a
spare bit for the fifth byte. The tag check can reject a candidate
before loading its suffix. The group variant tests up to three
tags together and preserves their original visit count.
The census counted 46,564,739 rejections in 305,560,222
suffix visits (15.24%). The instrumented parser checked
those rejections against the input bytes.

The position-list variants keep ordered snapshots for buckets with
nearby predecessors. The first refreshes the list during history
insertion and served 149,813,012 suffix visits
(49.03%) from the list. The query-only variant catches
up from the latest four predecessors and served 82,430,486
visits (26.98%). It recorded 23,831,873
position updates, compared with 89,577,212
for the insertion-time variant. The last variant waits until
the suffix search needs the list. It recorded 23,650,555
updates and served 82,351,624 visits (26.95%).
All three parsers retained the same total suffix visit count.

The native Mech gap variants use the existing halfword history
rows. The tagged variant uses the saved bit before checking a
suffix word. The literal-tail writer tries to pack two or three
literals with their following code in one accumulator update.

Every trial reproduced its paired control's 81 fixture streams
and all 12 pinned Silesia streams after independent inflation and
destination-prefix checks. The native workers preserved the
74 byte-identical and seven smaller fixture streams.

The paired screens used all six actor orders on dickens, mozilla,
nci, webster, and x-ray in each traversal. Machine load varied
during the screens. For example, the reverse webster libdeflate
median in the gap-links screen was 626.5 ms, compared with
416.2 ms forward in the C gap screen. Raw records retain both
traversals. The C rows pair with the exact four-predecessor
comparator. The Mech rows pair with the qualified fused writer.

| Candidate | Candidate time | Paired control | libdeflate | Candidate / libdeflate | Change vs paired control |
| --- | ---: | ---: | ---: | ---: | ---: |
| gap | 1.212474 s | 1.091854 s | 1.248857 s | 0.9709× | +11.05% |
| tag | 1.393062 s | 1.091890 s | 1.248781 s | 1.1155× | +27.58% |
| group | 1.438904 s | 1.091732 s | 1.248286 s | 1.1527× | +31.80% |
| dense-tail | 1.463383 s | 1.132712 s | 1.298799 s | 1.1267× | +29.19% |
| dense-snapshot | 1.263315 s | 1.128975 s | 1.295718 s | 0.9750× | +11.90% |
| late-snapshot | 1.294468 s | 1.179549 s | 1.345795 s | 0.9619× | +9.74% |
| gap-links | 2.277193 s | 1.949600 s | 1.386372 s | 1.6426× | +16.80% |
| tagged-links | 2.596714 s | 2.040439 s | 1.329967 s | 1.9525× | +27.26% |
| fused-literal-tails | 1.907799 s | 1.889648 s | 1.254172 s | 1.5212× | +0.96% |

[Raw observations and every verified stream](observations.json.gz) ·
[Summary and build pins](summary.json) ·
[Sources, canonical programs, and settings](source.tar.gz) ·
[Qualified Mech baseline](../neighbor-suffix-reuse/README.md)
