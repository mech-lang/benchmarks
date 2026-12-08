# Level 6 M1 candidate rejection and suffix admission

The first-word variants move the exact eight-byte match test after the original masked prefix check. The loop layouts preserve the old predecessor, visit budget, and selected match.
The suffix-boundary variant reads a bounded halfword from the allocated link row while testing the boundary. An unindexed suffix cannot reject the candidate. The lookahead retains its link-register selection.

Every trial preserved all 93 compressed streams. The 12 Silesia streams matched libdeflate at 67,509,984 bytes. The fixtures retained 74 matching streams and seven smaller streams. Independent inflation and destination-prefix checks passed.

The screen covered mozilla, mr, ooffice, osdb, sao, webster, and x-ray in both traversal orders with six actor orders each. The total difference sums the per-file median differences against the paired qualified worker. Mr's medians average the two traversals. Directional ratios use the paired blocks.

| Trial | Forward difference | Reverse difference | Mr (ms) | Paired Mr (ms) | Mr forward / libdeflate | Mr reverse / libdeflate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Check the masked prefix before the full first word | +6.869 ms | +5.601 ms | 106.526 | 106.278 | 1.06689× | 1.06660× |
| Keep mismatches in the initial loop | +12.025 ms | +11.175 ms | 107.015 | 106.225 | 1.07258× | 1.07291× |
| Keep mismatches in both loops | +11.379 ms | +0.496 ms | 107.150 | 108.127 | 1.07052× | 1.06531× |
| Keep mismatches in the lookahead loop | +3.105 ms | +9.735 ms | 107.656 | 107.981 | 1.06021× | 1.05629× |
| Read the suffix link before testing the prepared boundary | +2.195 ms | +2.546 ms | 117.775 | 117.502 | 1.06449× | 1.05696× |

## Full comparison

Keep mismatches in the lookahead loop took 1.801958 s against 1.904538 s for libdeflate at 0.94614×.
The paired qualified worker took 1.798785 s.
It won 81/81 fixtures and 10/12 Silesia files in both traversals.

| File | Candidate (ms) | Paired Mech (ms) | libdeflate (ms) | Forward ratio | Reverse ratio |
| --- | ---: | ---: | ---: | ---: | ---: |
| dickens | 125.081 | 124.711 | 140.445 | 0.89129× | 0.89088× |
| mozilla | 458.441 | 457.735 | 464.606 | 0.98863× | 0.98921× |
| mr | 105.833 | 106.134 | 99.701 | 1.07936× | 1.06247× |
| nci | 142.736 | 141.101 | 154.739 | 0.93839× | 0.91087× |
| ooffice | 74.296 | 74.009 | 75.019 | 0.98933× | 0.99181× |
| osdb | 73.654 | 73.498 | 81.553 | 0.90031× | 0.90158× |
| reymont | 73.842 | 74.030 | 84.205 | 0.87907× | 0.87919× |
| samba | 151.852 | 150.924 | 168.174 | 0.92320× | 0.89092× |
| sao | 94.682 | 94.223 | 104.487 | 0.90408× | 0.90810× |
| webster | 373.224 | 374.015 | 423.898 | 0.88030× | 0.88681× |
| x-ray | 102.873 | 103.012 | 78.563 | 1.29648× | 1.30681× |
| xml | 25.444 | 25.393 | 29.146 | 0.87387× | 0.86976× |

Every receipt replayed the measured object and executable byte for byte. The linked check verified the exact instruction changes and all 899 symbol addresses.

[Per-file medians and replay hashes](summary.json) · [All raw timing blocks and stream checks](observations.json.gz) · [Replay](replay.py) · [Starting qualified build](../retained-match-search/README.md)
