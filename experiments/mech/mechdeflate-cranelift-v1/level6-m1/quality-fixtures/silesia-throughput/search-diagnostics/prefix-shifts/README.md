# Level 6 M1 variable prefixes and lookahead

The qualified Mech build was sampled on Mr, X-ray, Mozilla, Webster, and Ooffice. The variable-prefix test and the deferred match check accounted for many of Mr's samples. [Profile samples and mapped instructions](profiles.json.gz)

Prefixes of five to eight required bytes reuse the verified minimum to prepare their mask.
Lookahead branches on the existing long-distance flag and materializes the Boolean only on its chosen path.
Lookahead carries the checked next position through admission and reuses the capped minimum length.
After the direct key load, the admitted case enters the chosen search without retesting the long flag.

## Full comparison

| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 1.774211 s | 1.778213 s | 1.874390 s | 81/81 | 10/12 |
| Reverse | 1.773660 s | 1.778711 s | 1.874206 s | 81/81 | 10/12 |
| Pooled | 1.773936 s | 1.778462 s | 1.874298 s | 81/81 in both | 10/12 in both |

Pooled Mech time was 0.94645× libdeflate. The matched comparison saved 4.53 ms and improved on the previous qualified time by 4.02 ms.
The remaining gap to 1.068877 s is 0.705059 s.

All 12 Silesia streams matched libdeflate byte for byte at 67,509,984 bytes.
The fixture streams remained 74 identical and 7 smaller.
All 93 outputs passed independent inflation and destination-prefix checks.
The refill bytes matched the previous qualified worker.

The per-file times average the two traversal medians. Ratios use the paired actor-order blocks.

| File | Mech | Paired Mech | libdeflate | Forward ratio | Reverse ratio | Pooled ratio |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| xml | 25.391 ms | 25.393 ms | 29.227 ms | 0.86600× | 0.86924× | 0.86762× |
| reymont | 71.462 ms | 71.704 ms | 81.254 ms | 0.87688× | 0.88085× | 0.87886× |
| webster | 368.291 ms | 368.742 ms | 416.057 ms | 0.88733× | 0.88614× | 0.88673× |
| dickens | 125.055 ms | 125.355 ms | 140.288 ms | 0.89121× | 0.89045× | 0.89083× |
| samba | 145.426 ms | 145.788 ms | 162.539 ms | 0.90043× | 0.89542× | 0.89792× |
| sao | 92.863 ms | 93.073 ms | 102.797 ms | 0.90458× | 0.90774× | 0.90616× |
| osdb | 71.008 ms | 71.123 ms | 78.256 ms | 0.90824× | 0.90706× | 0.90765× |
| nci | 135.980 ms | 136.070 ms | 148.609 ms | 0.91464× | 0.91852× | 0.91658× |
| mozilla | 457.657 ms | 458.242 ms | 464.744 ms | 0.98915× | 0.98339× | 0.98627× |
| ooffice | 71.433 ms | 71.500 ms | 72.081 ms | 0.99049× | 0.99339× | 0.99194× |
| mr | 106.459 ms | 106.973 ms | 99.991 ms | 1.06492× | 1.06548× | 1.06520× |
| x-ray | 102.910 ms | 104.500 ms | 78.455 ms | 1.31112× | 1.31135× | 1.31124× |

## All full comparisons

| Trial | Mech | mozilla forward | mozilla reverse | ooffice forward | ooffice reverse | Fixture wins in both | Silesia wins in both |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Enter the admitted short or long search directly | 1.773936 s | 0.98915× | 0.98339× | 0.99049× | 0.99339× | 81/81 | 10/12 |
| Shorten mask setup and use the existing long-admission bit | 1.777643 s | 0.98596× | 0.98485× | 0.99331× | 0.99571× | 81/81 | 10/12 |
| Reuse the next position and the admitted lookahead length | 1.777522 s | 0.98619× | 0.98725× | 0.99308× | 0.99023× | 81/81 | 10/12 |

## Seven-file screens

The screens covered mozilla, ooffice, mr, x-ray, osdb, sao, and webster.
Deltas sum the per-file median differences versus paired Mech. Per-file ratios use the paired blocks against libdeflate.

| Trial | Forward delta | Reverse delta | Mr forward | Mr reverse | X-ray forward | X-ray reverse |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Enter the admitted short or long search directly | -4.691 ms | -4.574 ms | 1.06577× | 1.06363× | 1.31054× | 1.31313× |
| Reuse the next position and the admitted lookahead length | -1.867 ms | -0.888 ms | 1.06822× | 1.06821× | 1.31304× | 1.31479× |
| Reject the first lookahead predecessor on a byte mismatch | +6.247 ms | +7.101 ms | 1.09621× | 1.09655× | 1.32148× | 1.32092× |
| Shorten mask setup and use the existing long-admission bit | -1.303 ms | -0.947 ms | 1.07020× | 1.06696× | 1.31516× | 1.31933× |
| Check the next position only while the visit budget remains | +4.005 ms | +4.289 ms | 1.07702× | 1.07774× | 1.31315× | 1.31231× |
| Shift the mismatching bytes and test the prefix first | +6.227 ms | +5.699 ms | 1.07647× | 1.07249× | 1.33142× | 1.33558× |

The packaged replay reproduced the object and worker byte for byte and checked all 899 symbol addresses.

[Full scores and build identities](summary.json) · [Every timing block and stream check](observations.json.gz)

[Replay command](replay.py) · [Replay inputs](native-inputs.tar.gz) · [Replayed hashes](replay-hashes.json) · [Linked text comparison](replay-link-check.json)

[Previous qualified run](../next-link-on-retry/README.md)

Run the replay with the frozen parent worker and the pinned link inputs.

```sh
python3 -B replay.py "$mech_replay_output" direct-lazy --base "$mech_frozen_parent" --host "$mech_fixture_host" --runtime "$mech_fixture_runtime" --allocator "$mech_allocator"
```
