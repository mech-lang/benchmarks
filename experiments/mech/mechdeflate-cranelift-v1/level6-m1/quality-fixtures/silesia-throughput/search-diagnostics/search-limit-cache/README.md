# Level 6 M1 input limit and vectorized refill

The four-byte input limit stays in a register across the hot search.
The cached limit also reconstructs the immutable input length where the original value was reloaded.
The parser writes the match distance to the stack when the match continuation first needs it.
The refill computes four sliding pairs of hash indices with SIMD operations.
Scalar head updates preserve their original order, including collisions within each group.
The lazy score takes a bounded arithmetic path and retains the overflow paths.

## Full comparison

| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 1.944607 s | 1.957512 s | 1.875498 s | 81/81 | 6/12 |
| Reverse | 1.943252 s | 1.957684 s | 1.875329 s | 81/81 | 6/12 |
| Pooled | 1.943929 s | 1.957598 s | 1.875414 s | 81/81 in both | 6/12 in both |

Pooled Mech time was 1.03653× libdeflate. The matched comparison saved 13.67 ms and improved on the previous qualified time by 11.21 ms.
The remaining gap to 1.068877 s is 0.875052 s.

All 12 Silesia streams matched libdeflate byte for byte at 67,509,984 bytes.
The fixture streams remained 74 identical and 7 smaller.
All 93 outputs passed independent inflation and destination-prefix checks.
The refill witness matched the sequential model over 528,236 positions in 66 cases.

The per-file times average the two traversal medians. Ratios use the paired actor-order blocks.

| File | Mech | Paired Mech | libdeflate | Forward ratio | Reverse ratio | Pooled ratio |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| xml | 26.935 ms | 26.929 ms | 29.285 ms | 0.91783× | 0.92016× | 0.91899× |
| webster | 395.373 ms | 397.095 ms | 416.236 ms | 0.94992× | 0.94906× | 0.94949× |
| reymont | 77.408 ms | 77.415 ms | 81.357 ms | 0.95579× | 0.94786× | 0.95182× |
| dickens | 134.209 ms | 134.645 ms | 140.713 ms | 0.95409× | 0.95389× | 0.95399× |
| nci | 144.281 ms | 148.545 ms | 148.962 ms | 0.96903× | 0.96706× | 0.96805× |
| samba | 158.772 ms | 160.152 ms | 162.707 ms | 0.97579× | 0.97699× | 0.97639× |
| osdb | 79.945 ms | 80.100 ms | 78.316 ms | 1.01886× | 1.02356× | 1.02121× |
| sao | 106.776 ms | 107.213 ms | 102.566 ms | 1.04130× | 1.04112× | 1.04121× |
| mozilla | 506.475 ms | 509.908 ms | 464.665 ms | 1.08725× | 1.08975× | 1.08850× |
| ooffice | 78.925 ms | 79.294 ms | 72.041 ms | 1.09494× | 1.09517× | 1.09506× |
| mr | 116.615 ms | 117.783 ms | 100.140 ms | 1.16565× | 1.16376× | 1.16470× |
| x-ray | 118.214 ms | 118.520 ms | 78.426 ms | 1.50796× | 1.50403× | 1.50599× |

## All full comparisons

| Trial | Mech | nci forward | nci reverse | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | --- | --- |
| Lazy-score arithmetic for bounded inputs | 1.943929 s | 0.96903× | 0.96706× | 81/81 and 81/81 | 6/12 and 6/12 |
| Early rejection of distant heads | 1.951436 s | 0.96389× | 0.96650× | 81/81 and 80/81 | 6/12 and 6/12 |

## Seven-file screens

The screens covered nci, osdb, reymont, samba, sao, webster, and xml.
Deltas sum the per-file median differences versus paired Mech.

| Trial | Forward delta | Reverse delta | osdb forward | osdb reverse |
| --- | ---: | ---: | ---: | ---: |
| Cached remaining input before initial search | -2.951 ms | -4.581 ms | 1.02275× | 1.01682× |
| Cached input length and deferred distance spill | -1.363 ms | -1.433 ms | 1.02152× | 1.03126× |
| Vectorized refill hashes and ordered head updates | -6.503 ms | -4.914 ms | 1.01833× | 1.02067× |
| Independent match-eligibility checks | -4.516 ms | -4.813 ms | 1.02470× | 1.02570× |
| Early rejection of distant heads | -9.733 ms | -10.655 ms | 1.03113× | 1.02642× |
| Lazy-score arithmetic for bounded inputs | -6.565 ms | -6.499 ms | 1.02098× | 1.01958× |

The packaged replay reproduced the object and worker byte for byte and checked all 899 symbol addresses.

[Full scores and build identities](summary.json) · [Every timing block and stream check](observations.json.gz)

[Replay command](replay.py) · [Replay inputs](native-inputs.tar.gz) · [Replayed hashes](replay-hashes.json) · [Linked text comparison](replay-link-check.json)

[Previous qualified run](../full-window-bounds/README.md)

Run the replay with the frozen parent worker and the pinned link inputs.

```sh
python3 -B replay.py "$mech_replay_output" fast-lazy-score --base "$mech_frozen_parent" --host "$mech_fixture_host" --runtime "$mech_fixture_runtime" --allocator "$mech_allocator"
```

## Follow-up profiles

Osdb, sao, and x-ray reproduced the qualified streams in the profiling host. The profile compared parser bytes, extension bytes, and refill bytes with the timed build. On osdb, the admission and initial search remained the two most sampled individual addresses. [Raw profile and build identities](follow-up-profile.tar.gz)
