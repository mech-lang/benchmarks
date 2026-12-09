# Descending Huffman lengths and scan records

The standard M1 build consumes all three frozen Level 6 Huffman length
walks and their descending clamp loops. The first open Level 6 edge is now
`2421 → 2420` in packed width assignment. The reduced driver reaches the
same function at `909 → 908`.

The Level 12 replay bounds a fresh pass to one short match record, at most
255 strictly increasing long records, and one header. A skipped byte can
write only its header. The fixed-capacity reservation is exactly 1,500,513
entries. The backward header walk at `2522 → 2521` uses the same cache
and decodes the count written by the scan. Checkpoint ordering, the outer
cache carry and selected entry work remain open at `476 → 475`. The
combined command surfaces the same Level 12 refusal.

The relocated alphabet witness passed C11 on this executable and all 21
focused tests passed against its compiler library.

    bash replay-frontiers.sh /path/to/mech /path/to/release/mech /path/to/new-results alphabet-witness
    python3 -B verify-tree-scan-slice.py /path/to/new-results tree-scan-slice-4d8f675
