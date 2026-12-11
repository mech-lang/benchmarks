# Checking append buffer spans before entering the cost phase

The checked caller verifies that the output allocation, cache view, and literal cost prefix fit without address overflow. It checks that each input view is disjoint from the writable allocation. The paired append loop keeps its count, literal, and per-run read checks. A rejected call follows the existing checked path. [Compiler commit](https://github.com/mech-lang/mech/commit/8283c165bbe4cbb201d4c0693a6c7197c17bfdf0)

The new program preserves the previous 294 register weights. The updated fingerprint belongs to the exact lowered phase and the layout names every head in the new emitted body. The original phase profiles for the other selected functions are still pinned by the package manifest. [Manifest](manifest.json) · [Build inputs](build) · [Source and decoded bytecode](forms)

In this matched, three-file diagnostic, the two compiled Level 12 objects used the same public runtime and peer. Each actor ran once per file for timing. Verification separately checked all original streams by hash and independent inflation. The first trial that moved the check inside the callee retained the computation in the hot machine loop. [First trial](diagnosis/append-packet-spans-screen-weighted.json) · [Caller guard](diagnosis/append-caller-spans-screen.json)

| File | Earlier Mech ms | Candidate Mech ms | libdeflate ms |
| --- | ---: | ---: | ---: |
| x-ray | 407.659 | 398.571 | 345.644 |
| sao | 366.678 | 363.872 | 384.592 |
| mr | 2247.205 | 2239.983 | 2269.199 |

## Public archive

The standard CLI produced the combined archive with SHA-256 `8ac56b802fd0248aa9916e1210f8128fdd62614ec63fcf794c144f7591db82bc`. The relocated C11 consumer passed. The Level 6 generated object matched the prior archive. All 186 public outputs matched the frozen streams and inflated independently. [Archive](mechdeflate.tar.gz) · [Consumer](consumer.stdout) · [Checksums](archive.sha256)

Each case used one call per actor, alternating which encoder ran first. The ratio is Mech elapsed time divided by libdeflate elapsed time. The raw rows keep every win and loss. [Level 6](observations/level6.json) · [Level 12](observations/level12.json)

| Level | Suite | Wins | Mech s | libdeflate s | Ratio |
| --- | --- | ---: | ---: | ---: | ---: |
| 6 | fixtures | 64/81 | 0.040416 | 0.057954 | 0.6974× |
| 6 | silesia | 0/12 | 2.779890 | 1.881414 | 1.4776× |
| 12 | fixtures | 65/81 | 0.350563 | 0.486981 | 0.7199× |
| 12 | silesia | 11/12 | 28.051977 | 33.592698 | 0.8351× |

In the packaged pass, Level 12 x-ray took 350.454 ms against 348.066 ms for libdeflate. The previous archive took 364.323 ms against 343.885 ms in its own pass. X-ray was the only Level 12 Silesia loss in both passes. [Per-file observations](observations/level12.json) · [Previous pass](../checked-history-workers/observations/archive-12.json)

The [standard build recipe](../checked-history-workers/README.md#rebuild) uses the pinned compiler and assembled source. The archive contains its configuration, profiles, limits, checked reports, and both encoder objects. [Replay commands](replay) · [Native tests](tests)
