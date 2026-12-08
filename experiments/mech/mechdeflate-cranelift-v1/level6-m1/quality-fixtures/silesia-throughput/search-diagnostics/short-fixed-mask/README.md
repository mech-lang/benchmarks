# Level 6 fixed masks for the first short search

The initial and lazy searches both compare the previous best length to
three. On the edge that admits lengths through three, the eight-byte
probe always uses the same four-byte prefix mask. The two native stubs
materialize that constant and preserve the original scratch value and
condition flags. Longer lengths use the existing calculation.

The stubs use 24 bytes in the existing parser padding. All 899 linked
text symbol addresses and the parser, refill, and dispatch entries are
fixed. The comparison verified that the two retargeted branches and the
six new instruction words are the only differences from the previous
worker. The object and executable replayed byte for byte.

## Full M1 comparison

| Traversal | Mech | Paired Mech | libdeflate | Fixture wins | Silesia wins |
| --- | ---: | ---: | ---: | ---: | ---: |
| Forward | 2.051822 s | 2.052984 s | 1.873618 s | 81/81 | 4/12 |
| Reverse | 2.053248 s | 2.055108 s | 1.874310 s | 81/81 | 4/12 |
| Pooled | 2.052535 s | 2.054046 s | 1.873964 s | 81/81 in both | 4/12 in both |

Dickens, reymont, webster, and xml won both traversals. The candidate
preserved 74 identical and seven smaller fixture streams. The 12 Silesia
outputs matched libdeflate at 67,509,984 bytes. All 93 streams and their
destination prefixes passed independent verification.

The pooled time is 3.05 ms below the previously qualified time of
2.055586 s. The matched comparison saved 1.51 ms. The remaining gap to
the 1.068877 s target is 0.983658 s.

Per-file times average the traversal medians. The directional scores
use the paired actor-order blocks.

| File | Mech | Paired Mech | libdeflate | Forward ratio | Reverse ratio |
| --- | ---: | ---: | ---: | ---: | ---: |
| xml | 28.211 ms | 28.238 ms | 29.221 ms | 0.96511× | 0.96576× |
| reymont | 80.293 ms | 80.354 ms | 81.268 ms | 0.98842× | 0.98416× |
| webster | 415.561 ms | 416.084 ms | 416.400 ms | 0.99588× | 0.99815× |
| dickens | 140.296 ms | 140.636 ms | 140.296 ms | 0.99904× | 0.99954× |
| nci | 153.280 ms | 153.267 ms | 148.804 ms | 1.02858× | 1.03464× |
| samba | 167.816 ms | 168.123 ms | 162.407 ms | 1.03218× | 1.03254× |
| osdb | 85.351 ms | 85.388 ms | 78.444 ms | 1.08686× | 1.08357× |
| sao | 114.279 ms | 114.097 ms | 102.631 ms | 1.11604× | 1.11074× |
| mozilla | 536.841 ms | 537.192 ms | 464.389 ms | 1.15592× | 1.15486× |
| ooffice | 83.338 ms | 83.422 ms | 71.999 ms | 1.15830× | 1.15711× |
| mr | 121.857 ms | 121.862 ms | 99.707 ms | 1.22342× | 1.22121× |
| x-ray | 125.414 ms | 125.384 ms | 78.397 ms | 1.60103× | 1.59835× |

[Full scores and medians](summary.json) · [All measurements and stream checks](observations.json.gz) ·
[Exact replay](replay.py) · [Replay inputs and proof](native-inputs.tar.gz) ·
[Replay hashes](replay-hashes.json) · [Linked text check](replay-link-check.json) ·
[Previous qualification and rebuild](../late-search-flags/README.md)

[Additional search and refill trials](additional-screens/README.md) ·
[Independent profiles of the next closest cases](profiles/README.md)
