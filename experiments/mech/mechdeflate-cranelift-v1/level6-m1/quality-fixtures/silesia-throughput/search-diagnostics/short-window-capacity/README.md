# Level 6 capacity shortcut at four direct appends

This build sends an admitted capacity check directly to the owner check at
four append sites. Growth and shared-owner cases keep their existing paths.
The short-input bounds are the same as in the full direct-append trial.
The native tests passed 2,400 append cases and 1,440 search cases, and the
linked worker reproduced the 81 fixture streams and 12 Silesia streams.

Each direction used all six actor orders against the qualified Mech worker
and libdeflate. The scores are geometric means of the paired block ratios.
The absolute file times average the two traversal medians.

| File | Mech | Paired Mech | libdeflate | Mech / libdeflate forward | Mech / libdeflate reverse |
| --- | ---: | ---: | ---: | ---: | ---: |
| xml | 30.562 ms | 30.590 ms | 31.475 ms | 0.96948× | 0.97271× |
| reymont | 83.100 ms | 83.435 ms | 82.813 ms | 1.00366× | 1.00448× |
| webster | 440.421 ms | 443.192 ms | 438.305 ms | 1.09432× | 1.08277× |
| dickens | 145.041 ms | 144.899 ms | 143.081 ms | 1.01719× | 1.01533× |

Reymont ran faster than paired Mech in all 12 blocks, by 0.52% forward and
0.24% reverse on the paired scores. XML was the sole libdeflate win in
both directions. Webster included several unusually long blocks with all
observations retained. This worker completed the four-file screen and
full stream verification.

[Scores and build identities](summary.json) · [All timing blocks and stream checks](observations.json.gz) ·
[Saved Cranelift input, layout, and build recipe](native-inputs.tar.gz) ·
[Short-input build and full timing](../short-numeric-phase/README.md)
