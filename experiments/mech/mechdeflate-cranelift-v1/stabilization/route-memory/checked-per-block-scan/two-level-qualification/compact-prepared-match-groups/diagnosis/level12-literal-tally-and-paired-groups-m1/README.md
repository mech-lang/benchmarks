# Literal tally layout and paired grouped tallies on M1

The six Level 12 diagnostic links use the published C11 entry and pinned libdeflate. Each Silesia row times one call per actor and verifies the exact stream by independent inflation.

| Build | Silesia file | Mech (ms) | libdeflate (ms) | Mech / libdeflate |
| --- | --- | ---: | ---: | ---: |
| Earlier matcher with literal fallthrough | mr | 2280.770 | 2268.894 | 1.00523× |
| Earlier matcher with literal fallthrough | sao | 361.373 | 385.231 | 0.93807× |
| Earlier matcher with literal fallthrough | x-ray | 348.774 | 347.262 | 1.00436× |
| Earlier matcher with literal fallthrough | xml | 993.657 | 1219.469 | 0.81483× |
| Current matcher with literal fallthrough | mr | 2268.942 | 2269.263 | 0.99986× |
| Current matcher with literal fallthrough | sao | 361.933 | 384.762 | 0.94067× |
| Current matcher with literal fallthrough | x-ray | 349.528 | 345.599 | 1.01137× |
| Current matcher with literal fallthrough | xml | 988.745 | 1219.410 | 0.81084× |
| Earlier matcher with literal fallthrough and paired groups | mr | 2277.674 | 2271.087 | 1.00290× |
| Earlier matcher with literal fallthrough and paired groups | sao | 361.043 | 384.876 | 0.93808× |
| Earlier matcher with literal fallthrough and paired groups | x-ray | 355.798 | 367.892 | 0.96713× |
| Earlier matcher with literal fallthrough and paired groups | xml | 990.751 | 1299.540 | 0.76239× |
| Current matcher with literal fallthrough and paired groups | mr | 2274.503 | 2268.863 | 1.00249× |
| Current matcher with literal fallthrough and paired groups | sao | 361.886 | 384.359 | 0.94153× |
| Current matcher with literal fallthrough and paired groups | x-ray | 354.459 | 345.230 | 1.02673× |
| Current matcher with literal fallthrough and paired groups | xml | 988.074 | 1218.782 | 0.81071× |
| Current matcher with match fallthrough | mr | 2275.654 | 2268.744 | 1.00305× |
| Current matcher with match fallthrough | sao | 362.295 | 384.688 | 0.94179× |
| Current matcher with match fallthrough | x-ray | 347.745 | 345.005 | 1.00794× |
| Current matcher with match fallthrough | xml | 987.709 | 1218.553 | 0.81056× |
| Earlier matcher with paired groups and the original tally layout | mr | 2268.268 | 2427.346 | 0.93446× |
| Earlier matcher with paired groups and the original tally layout | sao | 382.169 | 392.359 | 0.97403× |
| Earlier matcher with paired groups and the original tally layout | x-ray | 344.717 | 345.376 | 0.99809× |
| Earlier matcher with paired groups and the original tally layout | xml | 987.402 | 1218.984 | 0.81002× |

The earlier matcher with paired groups and the original tally layout won all four Silesia comparisons. Its libdeflate mr observation took 2427.346 ms. The earlier matcher’s unpaired control measured 2276.412 ms for libdeflate on the same file.
The earlier matcher with literal fallthrough and paired groups won x-ray against a 367.892 ms libdeflate observation. Both its x-ray and xml comparator times were higher than the other trials.

## Focused fixture traversals

Nine warmed fixtures were timed in both directions with the published archive and the paired-group candidate using the original tally layout.
The published archive won four forward comparisons and the candidate won eight. Both won all nine reverse comparisons.
The common forward miss was `16384-distribution-change` at 1.02442× for the archive and 1.02311× for the candidate. The candidate won `prefix-random-16384` forward at 0.98974×.

[Silesia timings](timings.csv) · [Fixture summary](fixture-summary.json.gz) · [Object and profile hashes](identities.json)
