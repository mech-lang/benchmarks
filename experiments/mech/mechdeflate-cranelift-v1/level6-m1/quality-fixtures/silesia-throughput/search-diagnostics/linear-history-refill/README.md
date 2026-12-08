# Level 6 linear history refill on Apple M1

The refill computes the start of each history row once for an admitted
group in a single 32 KiB epoch. The standalone variant performs the
same ordered hash and gap updates in a private Cranelift function.
The walking-pointer variant advances the two output pointers together
and writes each group at fixed offsets from those pointers.

The packed variant calculates four halfword gaps together. The old
low 15 bits subtract without inter-lane borrows because the epoch
ordinal has its high bit set. The old high bits then correct the
packed result before a 64-bit store.

The emitted guards and loops checked 170 admitted cases and 57
fallbacks. The long-fill witness checked 524,336 positions in 40
cases across both ring boundaries and repeated buckets. The native
helpers also passed the long-fill witness. Each worker reproduced
all 81 fixture and 12 Silesia streams and destination prefixes
after independent inflation.

## Four-file timing screen

The screen used dickens, reymont, webster, and xml. All six actor
orders ran in each direction.

| Refill | Mech | Paired Mech | libdeflate | Time change vs paired Mech |
| --- | ---: | ---: | ---: | ---: |
| Linear offsets | 0.701354 s | 0.704637 s | 0.667331 s | -0.47% |
| Standalone refill | 0.698641 s | 0.704586 s | 0.667002 s | -0.84% |
| Packed gap writes | 0.702029 s | 0.704614 s | 0.667257 s | -0.37% |
| Standalone refill with walking pointers | 0.697979 s | 0.704826 s | 0.667660 s | -0.97% |

## Full comparisons and fixed dispatch placement

The first walking-pointer executable won 81/81 fixtures forward
and 80/81 in reverse. The reverse loss was prefix-natural-32767
at 1.01481× libdeflate's time. XML's paired timing ratios
were 1.00123× forward and 0.99992× reverse.

The 32,767-byte fixture goes through the original parser. The second
executable puts the kernel before the dispatch and keeps the dispatch
address and text length from the qualified build. The linker check
confirmed 995,968 identical bytes of linked
text before the new parser and all 64 bytes
of the dispatch itself.

| Walking-pointer build | Mech Silesia | Paired Mech | libdeflate | Fixture wins forward / reverse |
| --- | ---: | ---: | ---: | ---: |
| Initial placement | 2.138247 s | 2.161102 s | 1.875899 s | 81/81 / 80/81 |
| Fixed dispatch placement | 2.139772 s | 2.160679 s | 1.875275 s | 81/81 / 81/81 |

The fixed build saved 20.91 ms in the
paired run. The prior qualified time was 2.160736 s.
The full fixture run used three cycles of all six actor orders
in each direction. All 74 matching streams and seven smaller streams
were preserved. The Silesia streams matched libdeflate byte for byte,
totaling **67,509,984 bytes**.

The fixed build won 0/12 Silesia timings forward and 1/12 in
reverse. XML's paired timing ratios were 1.00078×
forward and 0.99877× reverse. The table averages each
file's two traversal medians.

| File | Paired Mech | Mech | libdeflate | Mech / libdeflate |
| --- | ---: | ---: | ---: | ---: |
| xml | 29.905 ms | 29.205 ms | 29.222 ms | 0.9994× |
| reymont | 84.666 ms | 84.180 ms | 81.067 ms | 1.0384× |
| webster | 442.043 ms | 437.860 ms | 417.160 ms | 1.0496× |
| dickens | 148.519 ms | 147.947 ms | 140.443 ms | 1.0534× |
| nci | 159.730 ms | 157.349 ms | 148.984 ms | 1.0561× |
| samba | 177.421 ms | 174.771 ms | 162.796 ms | 1.0736× |
| osdb | 90.091 ms | 88.947 ms | 78.145 ms | 1.1382× |
| sao | 120.122 ms | 119.156 ms | 102.789 ms | 1.1592× |
| mozilla | 562.456 ms | 557.201 ms | 464.495 ms | 1.1996× |
| ooffice | 87.376 ms | 86.735 ms | 72.050 ms | 1.2038× |
| mr | 126.886 ms | 125.989 ms | 99.611 ms | 1.2648× |
| x-ray | 131.465 ms | 130.434 ms | 78.513 ms | 1.6613× |

[Full timing and fixture results](summary.json) · [Every timing block and stream check](observations.json.gz)

The replay reproduced the native object and executable byte for byte
and verified all three kernel call targets. The replay also reproduced
the qualified short-input code and dispatch bytes.

[Replay command](replay.py) · [Native inputs](native-inputs.tar.gz) ·
[Build identities](build-pins.json) · [Replay hashes](replay-hashes.json) ·
[Fixed layout check](replay-anchor-check.json) ·
[Previous qualification](../search-hit-continuation/README.md)

## Instruction samples

The profiling host used the emitted parser and kernel from the fixed
build and reproduced its streams on xml and webster.

| File | Samples | Refill kernel | Initial and lazy search |
| --- | ---: | ---: | ---: |
| xml | 633 | 14.7% | 40.1% |
| webster | 1,425 | 13.9% | 19.1% |

[Instruction samples and resolved blocks](stable-profile.json.gz) ·
[Profiling sources and recordings](stable-profile-inputs.tar.gz)
