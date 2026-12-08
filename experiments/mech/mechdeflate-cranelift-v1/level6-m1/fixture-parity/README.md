# Level 6 fixture parity on Apple M1

These measurements cover the 81 named fixtures on Apple M1 with macOS 15.6.1.
Mech used Cranelift objects linked to the same fixture host as libdeflate.
Input and prefix preparation happened before the clock started. The clock
covered a fresh encoder call through returned output ownership. zlib inflated
every actor's stream, and the host checked input and prefix preservation.

Each direction visited all fixtures. A direction used 18 timing blocks per
fixture, with three repeats of all six actor orders. A win means the paired
time ratio is at most one in both directions. The average positive margin
assigns zero to wins and divides the total remaining slowdown by 81.

| Level 6 build | Wins in both directions | Average positive margin | Total compressed bytes |
| --- | ---: | ---: | ---: |
| Initial Mech encoder | 34/81 | 200.63% | 2,585,416 |
| Previous Mech candidate | 81/81 | 0.00% | 2,734,190 |
| Current Mech candidate | 81/81 | 0.00% | 2,734,190 |
| Pinned libdeflate | | | 2,555,922 |

The current encoder packs each match key with its position and separates
unsuccessful probes from token writes. The tally and writer reuse the
length recipe and distance class stored in each match token. All 81
streams matched the preceding build. The closest forward pair was
`128-biased-dynamic` at 0.7857×. The closest reverse pair was `128-biased-dynamic` at
0.8161×. The candidate wrote 6.97% more bytes than libdeflate in aggregate.

Compiling the saved canonical bytecode reproduced the source-built
Cranelift object. The replayed build matched all file-backed sections of the
measured workers and all 243 compressed fixture streams.
Both Level 6 native integration tests passed. The round-trip test uses a
24,576-block compile limit for the expanded encoder.

[Per-fixture summary](summary.json) · [Raw timings and stream hashes](observations.json.gz) · [Build identities](build-pins.json) · [Preceding 81-win checkpoint](checkpoint-81-dba5250f.json.gz) · [Previous 81-win checkpoint](checkpoint-81-63fa0c6f.json.gz) · [Earlier 81-win checkpoint](checkpoint-81-218a8b27.json.gz) · [First 81-win checkpoint](checkpoint-initial-81.json.gz) · [Prior 61-win checkpoint](checkpoint-61.json.gz) · [Silesia holdout](../silesia-holdout-7/README.md)

## Replay

Prepare the 81 fixtures with the repository's `mechdeflate-81-v1/replay_timings.py`
using `--prepare-only`. Use the libdeflate revision pinned in `build-pins.json`,
with `source/deploy.h` from the archived deployment support. Decompress
`inputs/c_alloc/libdeflate-alloc.o.gz` and `inputs/c_arm/libdeflate-arm.o.gz`
into the same libdeflate source directory. Use `mechdeflate-cranelift-v1/support`
from the benchmark repository for `pinned_allocator.rs` and `mimalloc-2.1.7.o`.
The builder verifies the fixed reference inputs before linking. [Archived deployment support](https://github.com/mech-lang/benchmarks/tree/b82ccd21de24cfe3b344732eb3610e2ba1dbc8e0/archive/compiler/mech-pr-995-be392dedfe/source/benchmarks/mech-deflate/native-profile/native-compact-20261116/evidence/minimal-deployment)

```sh
python3 build.py --source /path/to/mech --compiler /path/to/mech-cli \
  --reference /path/to/pinned-libdeflate --support /path/to/allocator-support \
  --output /tmp/mech-level6-fixture-workers

python3 measure.py /path/to/prepared/fixtures.json /tmp/mech-level6-fixture-run \
  --cycles 3 --actor control=/tmp/mech-level6-fixture-workers/control \
  --actor candidate=/tmp/mech-level6-fixture-workers/candidate \
  --actor libdeflate=/tmp/mech-level6-fixture-workers/libdeflate
```
