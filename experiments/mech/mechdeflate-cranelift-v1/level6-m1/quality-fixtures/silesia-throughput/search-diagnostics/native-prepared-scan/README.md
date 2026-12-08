# Level 6 M1 search and lookahead on prepared windows

Three Cranelift scans read the same prepared predecessor rows and write into caller-owned match and frequency buffers. The scalar scan tests the prefix and suffix with separate four-byte reads. The word scan combines overlapping checks when the current length floor is below eight. The split scan chooses a dedicated retry loop once per retained match and removes the width-mode branch from repeated candidate visits.

The independent byte model checked 45 synthetic cases and 4,916,665 bytes across 300 sampled Silesia ranges. Every scan agreed on the frontier, pending lookahead, match tokens and frequency increments. Destination canaries held. Replaying the packaged inputs reproduced the three native kernels and every saved correctness digest.

Each three-actor range uses all six actor orders. Absolute rates are medians in ns per input byte. The last two columns use medians of within-block ratios to scalar, which have a different aggregation order.

| File | Scalar | Word | Split | Word change | Split change |
| --- | ---: | ---: | ---: | ---: | ---: |
| dickens | 10.647 | 11.059 | 11.110 | +4.66% | +4.76% |
| mozilla | 5.757 | 5.945 | 6.002 | +3.07% | +3.06% |
| mr | 11.444 | 11.661 | 11.412 | +1.84% | +0.54% |
| nci | 2.429 | 2.566 | 2.435 | +2.79% | -0.28% |
| ooffice | 7.671 | 7.995 | 8.000 | +2.46% | +3.77% |
| osdb | 4.164 | 4.150 | 3.999 | +1.40% | +2.59% |
| reymont | 9.837 | 10.423 | 10.150 | +4.56% | +2.41% |
| samba | 4.678 | 4.826 | 4.621 | +2.63% | +0.99% |
| sao | 9.762 | 10.024 | 10.082 | +2.04% | +2.67% |
| webster | 7.495 | 7.719 | 7.797 | +3.93% | +4.85% |
| x-ray | 7.219 | 7.456 | 7.496 | +2.80% | +3.78% |
| xml | 1.287 | 1.264 | 1.206 | +0.54% | -4.30% |

The pooled paired ratios were +2.79% for word and +2.48% for split over 1,800 blocks. Splitting reduced Mr's median penalty from +1.84% to +0.54%. X-ray's penalty rose from +2.80% to +3.78%. In the separate six-file two-actor run, word was +2.43% over 900 blocks.

The tests time only the prepared scan. They reuse the input, rows and allocated output buffers. They exclude history preparation, boundary handoffs to the full parser, and bit output. Their correctness checks cover prepared ranges. The qualified end-to-end result remains **1.771395 s**, with **81/81** fixture timing wins in both directions and the 12 Silesia streams byte-identical to libdeflate.

Extract the inputs to a scratch directory. From the package root, use absolute paths to the pinned Silesia corpus and Cranelift emitter. The emitter digest is in the summary. Add `--verify-only` to replay the correctness witness.

```sh
cd native-prepared-scan
python3 -B compare.py "$silesia_dir" "$new_measurement_dir" --emitter "$pinned_emitter" --refill-native ../pinned/refill --split --files dickens mozilla mr nci ooffice osdb reymont samba sao webster x-ray xml
```

[Three-actor observations](three-actor-observations.json.gz) · [Two-actor observations](two-actor-observations.json.gz) · [Summary and hashes](summary.json) · [Replay inputs](inputs.tar.gz) · [Starting qualification](../retained-match-search/README.md)
