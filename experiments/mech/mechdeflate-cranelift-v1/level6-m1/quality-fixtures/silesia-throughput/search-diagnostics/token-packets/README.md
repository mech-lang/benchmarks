# Level 6 compression on Apple M1

The parallel Mech encoder took **1.146965 s** across Silesia. Libdeflate took **1.954614 s**. Mech used **0.58680×** libdeflate’s time. Libdeflate took **1.70416×** Mech’s time.

| Suite | Median wins in both orders | Per-case 95% wins in both orders | Simultaneous 95% wins in both orders |
| --- | ---: | ---: | ---: |
| Fixtures | 81/81 | 81/81 | 80/81 |
| Silesia | 12/12 | 12/12 | 12/12 |

The 21 sessions each measured both actors in both traversal orders. The harness warmed each actor and swapped execution order within each case. Each session contributed one geometric mean of the paired time ratios per case and traversal. The median and two-sided exact sign intervals use those session ratios. The joint intervals cover all 186 case and traversal combinations with at least 95.88% confidence under the paired-session sampling assumptions. A win requires each upper bound to be below 1. The Silesia totals sum the per-file median times averaged over the two traversals.

All 12 Silesia streams matched libdeflate byte for byte at 67,509,984 total bytes. The fixtures retained 74 identical streams and 7 smaller streams. Every stream passed independent inflation and destination-prefix validation.

## Closest confidence limits

| Suite | Case | Forward median | Forward upper limit | Reverse median | Reverse upper limit |
| --- | --- | ---: | ---: | ---: | ---: |
| fixtures | prefix-natural-8192 | 0.92384× | 1.01894× | 0.95421× | 0.99001× |
| fixtures | prefix-natural-1048576 | 0.98835× | 0.99605× | 0.98192× | 0.98669× |
| fixtures | prefix-natural-131072 | 0.97885× | 0.99433× | 0.97331× | 0.98822× |
| fixtures | heldout-window-32767 | 0.94541× | 0.98373× | 0.93889× | 0.95235× |
| fixtures | prefix-natural-262144 | 0.96423× | 0.97090× | 0.96554× | 0.97688× |
| silesia | x-ray | 0.78148× | 0.93012× | 0.79003× | 0.93293× |

## Native worker

The producer groups up to eight finalized matches and their Huffman frequency updates. The encoder checks the active scan boundary, match floor, owner aliases, and destination capacity before consuming a group. In the counted concurrent discovery run it applied 1,154,051 groups covering 9,232,376 matches. Peak resident memory for Mozilla in the discovery run was 98.9 MiB. The benchmark uses three producer threads for the large-input route and the frozen serial encoder for small inputs.

[Every case and traversal](timings.md) · [Machine-readable scores](summary.json) · [All sessions](sessions.tar.gz) · [Session plan](plan.json) · [Verified streams](verified.json)

[Discovery observations](discovery.json.gz) · [Build identities](build-summary.json) · [Source bundle](rebuild-inputs.tar.gz) · [Replay hashes](replay-verified-build.json) · [Replayed streams](replay-verified-streams.json)

## Replay

The pinned serial parent and link inputs are the same ones used in the previous qualified run. The commands below rebuild the parallel worker, verify the raw measurements, and repeat the same confirmation plan.

```sh
python3 -B replay.py "$rebuild_dir" --variant retained --base-artifact "$base_artifact" --fixture-runtime "$fixture_runtime" --allocator "$allocator_object"
python3 -B recompute.py "$audit_dir"
python3 -B confirm.py "$fixture_measurer" "$fixture_inventory" "$silesia_dir" "$rebuild_dir/encoder/worker" "$libdeflate_worker" "$new_run_dir"
```

[Previous qualified run](../retained-match-search/README.md)
