# Does the empty-call shift recur when order changes?

The first six reused Level 6 empty batches in the [tuned run](../../results/m1-native28/raw.txt) took 77.64–79.59 ns per Mech call. Later batches fell to 22.05–23.76 ns. C also shifted, one batch later. The fresh 32-byte Level 12 case in the [default run](../../results/m1-nativedefault28/raw.txt) missed by v3 despite winning eight rounds. Keep both original results in the full score.

Before any follow-up timing, commit this plan and the [diagnostic](order.py). Verify both full worker pins, [tuned](../../native28.json) and [default](../../nativedefault28.json). Take every original v3 record up to and including 32 bytes, with both alternating controls. Keep all 16 packets unchanged, with both policies, four rotating roles, 12 rounds, 512 calls each and the same correctness checks. Run once in published order for tuned then default, then once in reverse order for default then tuned. Start a new process for each run and do no other work during collection.

Report the same published medians, within-round differences, elapsed and CPU times and threads for all short records in the full run and both repeat orders. Replay raw files twice in fresh directories and require matching tables. This is an order diagnostic with no substitute scores, discarded rounds or causal claim.

```sh
python3 -B order.py collect "$BASE" "$STAGE" raw
python3 -B order.py replay raw results
```
