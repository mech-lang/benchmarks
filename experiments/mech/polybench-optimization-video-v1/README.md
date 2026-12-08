# PolyBench optimization history video

[Watch the published animation](https://mech-lang.org/benchmarks/mech-polybench-optimization-60fps.mp4).

This package renders the recorded Mech/C trajectory for all 30 PolyBench MINI
programs across 298 compiler commits. The 60 fps animation compresses gaps in
the plotted timeline, shows the Thin host, Sets swapped, and Full Set
boundaries, and ends on the full timeline.

The benchmark host is an Apple M3 Mac with eight CPU cores and 16 GB of unified
memory, running macOS 26.2. The recorded compiler commits use Mech 0.3.6 and
Cranelift 0.131.3.

Apple Clang 15.0.0 (`clang-1500.3.9.4`) compiled the PolyBench/C 4.2.1 beta
MINI reference at `-O3` with `-fno-fast-math` and `-ffp-contract=off`. The 30 C binaries in
the final compiled-entry comparison match the strict kernel hashes in the
baseline record. [Archived C build metadata](https://github.com/mech-lang/mech/blob/460e8fe546d0930f66c9fc5d752b81a6ed078df2/hosts/gpu/tests/fixtures/polybench/baseline-m3-mini.json)

## Render on macOS

Use Node.js 20 or later, Google Chrome, and the Xcode Command Line Tools. The
encoder and decoder use macOS AVFoundation. Set `CHROME_BIN` if Chrome is
installed outside `/Applications`.

From the repository root, render the Mech blog palette:

```sh
node experiments/mech/polybench-optimization-video-v1/render.mjs /tmp/polybench-video
```

The output contains `polybench-optimization.mp4`, `timing.json`, and decoded
review frames. The renderer checks the ratios and milestone behavior and
verifies the 1920 × 1080 H.264 video at 60 fps. This snapshot produces 3,324
frames over 55.40 seconds. Elapsed time follows the sweep inside the chart and
just to its right. Each caption stays above the checkpoint number, SHA, and
commit message until the next phase. The opening and milestone underlines
draw before the timeline advances. At each milestone, the underline stays
solid through the zoom and fades when the next benchmark checkpoint appears.
The success caption appears when all 30 benchmarks are confirmed below C parity. Its underline
finishes before the dots light up from top to bottom and stays visible through
the overview zoom-out.

The reference Mech-palette video was rendered on macOS 26.2 (arm64) with
Node.js 26.13.0, Chrome 158.0.8127.108, and Apple Swift 5.10.
Its SHA-256 is
`5eebd06df726f5c615fc0b7fbb7d65e64a0399642f453f7217fd70b39d461f71`.

Preview the milestone and final frames without encoding a video. This also
exports the separate interval figure as `check-confidence.png`.

```sh
node experiments/mech/polybench-optimization-video-v1/render.mjs --preview /tmp/polybench-preview
```

Reproduce the palette of the [first published version](https://gitlab.com/mech-lang/web/website/-/blob/8f9020ee033d5490d0d017e354eda4cecdceb136/public/benchmarks/mech-polybench-optimization-60fps.mp4)
with `--palette original`:

```sh
node experiments/mech/polybench-optimization-video-v1/render.mjs --palette original /tmp/polybench-original
```

## Render inputs

- [data.json](data.json) is the exact timing snapshot used by the video. It
  includes the individual ratios, cohort membership, compiler SHAs, measurement
  receipts, active hours, zoom settings, and recorded confidence bounds.
- [final-entry-confidence.json](final-entry-confidence.json) records the
  exact point estimates and two-sided 95% intervals for the final compiled-entry
  comparison. Each circle marks a Mech/C estimate and its whiskers show the
  interval. All 30 upper bounds fall below the 1× C-parity line. The snapshot
  links to the original report in the compiler repository.
- [frame.html](frame.html) and [animation.js](animation.js) define the chart,
  tables, labels, camera, and phase transitions. [palettes.json](palettes.json)
  maps the published Mech colors to the video. The default uses the blog's
  dark canvas and cream text, blue for Partition A, coral for Partition B,
  gold for milestones, and green for parity. The role labels change at the
  swap. The Full Set view labels both partitions as Optimization and shows
  each partition's geometric mean in its color. The summary gives the combined
  full-set ratio. [Mech palette](https://mech-lang.org/benchmarks/mech-palette.css)
  · [Blog stylesheet](https://mech-lang.org/css/blog.css)
- [render.mjs](render.mjs) schedules the frames in headless Chrome.
  [encode.swift](encode.swift) writes the H.264 stream and
  [inspect.swift](inspect.swift) checks the frame times and decodes review frames.

Each row in `data.json`'s `receipts` records the timing revision and report path
under `sourceRoot`, plus the associated compiler SHA. The Thin host marker
begins the compact-host compiled-entry series. The earlier points retain the
archived managed JIT measurements. The Full Set confidence measurements use the
saved 95% upper Mech/C bound to mark results below parity. The end snapshot uses
compiler commit `38373ecb6ea23a8856168c5e5904cca962b362b3`.
[Compiler PR #1001](https://github.com/mech-lang/mech/pull/1001)
· [Final timing evidence](https://github.com/mech-lang/mech/tree/c06e7f920691a6286d1eb06947be6ee364a6ed47/hosts/gpu/tests/fixtures/polybench/qualification/parity-confidence/inlined-stencil-placement)

The SHA-256 of `data.json` is
`8c0513b4abb48e063d45d459e07ab95080b879aae11190a64fc34a7e96ee0d71`.
