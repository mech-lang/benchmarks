# Level 6 M1 search cutoffs and returns

The main search and lookahead combine the next-position cutoff, nice length, and visit budget into one branch.

## Full comparison

| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 1.912176 s | 1.915214 s | 1.873742 s | 81/81 | 8/12 |
| Reverse | 1.911083 s | 1.915475 s | 1.874330 s | 81/81 | 8/12 |
| Pooled | 1.911629 s | 1.915344 s | 1.874036 s | 81/81 in both | 8/12 in both |

Pooled Mech time was 1.02006× libdeflate. The matched comparison saved 3.72 ms and improved on the previous qualified time by 3.98 ms.
The remaining gap to 1.068877 s is 0.842752 s.

All 12 Silesia streams matched libdeflate byte for byte at 67,509,984 bytes.
The fixture streams remained 74 identical and 7 smaller.
All 93 outputs passed independent inflation and destination-prefix checks.
The refill bytes matched the previous qualified worker.

The per-file times average the two traversal medians. Ratios use the paired actor-order blocks.

| File | Mech | Paired Mech | libdeflate | Forward ratio | Reverse ratio | Pooled ratio |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| xml | 26.700 ms | 26.746 ms | 29.299 ms | 0.91171× | 0.91120× | 0.91145× |
| webster | 393.436 ms | 394.575 ms | 416.149 ms | 0.94429× | 0.94592× | 0.94511× |
| reymont | 77.003 ms | 77.209 ms | 81.125 ms | 0.94779× | 0.94821× | 0.94800× |
| dickens | 134.046 ms | 134.306 ms | 140.259 ms | 0.95638× | 0.95559× | 0.95599× |
| nci | 142.494 ms | 142.727 ms | 149.008 ms | 0.95705× | 0.95512× | 0.95609× |
| samba | 155.738 ms | 155.999 ms | 162.812 ms | 0.95763× | 0.95981× | 0.95872× |
| osdb | 76.473 ms | 76.584 ms | 78.156 ms | 0.97796× | 0.97865× | 0.97831× |
| sao | 102.219 ms | 102.494 ms | 102.537 ms | 0.99659× | 0.99628× | 0.99644× |
| mozilla | 495.111 ms | 496.144 ms | 464.553 ms | 1.06528× | 1.06461× | 1.06494× |
| ooffice | 77.514 ms | 77.677 ms | 72.008 ms | 1.07749× | 1.07681× | 1.07715× |
| mr | 115.414 ms | 115.505 ms | 99.720 ms | 1.15781× | 1.15508× | 1.15644× |
| x-ray | 115.481 ms | 115.380 ms | 78.413 ms | 1.47469× | 1.44931× | 1.46194× |

## All full comparisons

| Trial | Mech | mozilla forward | mozilla reverse | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | --- | --- |
| Combine the search stop tests | 1.911629 s | 1.06528× | 1.06461× | 81/81 and 81/81 | 8/12 and 8/12 |
| Combine stop tests and simplify long exits | 1.911411 s | 1.06717× | 1.07204× | 81/81 and 81/81 | 8/12 and 8/12 |

The selected build had a Mozilla margin of 1.06494× libdeflate. The quickest measured total was 1.911411 s for the trial that also simplified long exits, with Mozilla at 1.06960×.

## Seven-file screens

The screens covered mozilla, ooffice, mr, x-ray, osdb, sao, and webster.
Deltas sum the per-file median differences versus paired Mech.

| Trial | Forward delta | Reverse delta | mozilla forward | mozilla reverse | sao forward | sao reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Check the input bound early and combine stop tests | -1.921 ms | -0.805 ms | 1.06827× | 1.06690× | 0.99915× | 0.99834× |
| Read the literal claim during selection and combine stop tests | -2.407 ms | -2.985 ms | 1.06641× | 1.06305× | 0.99905× | 0.99631× |
| Combine the search stop tests | -1.768 ms | -3.814 ms | 1.06067× | 1.06446× | 0.99926× | 0.99478× |
| Combine rejected-predecessor checks and search stop tests | +28.753 ms | +28.222 ms | 1.08579× | 1.09331× | 1.01798× | 1.01092× |
| Combine stop tests and simplify long exits | -4.376 ms | -3.505 ms | 1.06495× | 1.06261× | 0.99494× | 0.99597× |
| Read the input word alongside the two head lookups | +3.194 ms | +1.420 ms | 1.07053× | 1.07086× | 1.00252× | 1.00116× |

The packaged replay reproduced the object and worker byte for byte and checked all 899 symbol addresses.

[Full scores and build identities](summary.json) · [Every timing block and stream check](observations.json.gz)

[Replay command](replay.py) · [Replay inputs](native-inputs.tar.gz) · [Replayed hashes](replay-hashes.json) · [Linked text comparison](replay-link-check.json)

[Previous qualified run](../short-search-handoff/README.md)

Run the replay with the frozen parent worker and the pinned link inputs.

```sh
python3 -B replay.py "$mech_replay_output" folded-cutoffs-checked --base "$mech_frozen_parent" --host "$mech_fixture_host" --runtime "$mech_fixture_runtime" --allocator "$mech_allocator"
```

## Boundary checks and follow-up profile

The cutoff witness decoded the selected machine words and checked 114,244 combinations of unsigned next positions, cutoffs, lengths, and remaining visits.

[Cutoff witness script](check-cutoff-encoding.py) · [Witness result](cutoff-witness.json)

The profiling host verified the selected parser and refill bytes and reproduced the streams on mozilla, ooffice, and mr.

[Profile build identities and observations](follow-up-profile.tar.gz)
