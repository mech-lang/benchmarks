# AArch64 bit-field MechDeflate archive on Apple M1

The standard release CLI emitted one static library with Levels 6 and 12. Both program objects are byte-identical to their checked diagnostic counterparts. The relocated C11 consumer passed, including denial and retry at the same work and backing limits as the previous archive. The concurrent Level 6 checks and 8 MiB fallback passed. All 186 compressed streams matched their frozen outputs and inflated independently. [Compiler revision](https://github.com/mech-lang/mech/commit/090dfc28eda5566f8222b2f2d890bc119b4ea064) · [Archive](mechdeflate.tar.gz) · [Archive checksum](archive.sha256) · [Program objects](program-objects.sha256) · [C11 checks](checks)

## Direct comparison against libdeflate

The existing C11 driver made one timed invocation per actor and case, alternating implementation order. Counts cover all 81 fixtures and all 12 Silesia files. The row files preserve elapsed and thread CPU time, stream size, identity and every loss. The previous package has its own measurements. [Level 6 rows](level6.json.gz) · [Level 12 rows](level12.json.gz) · [Previous package](../../cost-cursors-and-bookkeeping)

| Level | Suite | Prior wins | New wins | Mech s | libdeflate s | Mech / libdeflate |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 6 | Fixtures | 66/81 | 65/81 | 0.040605 | 0.059435 | 0.6832× |
| 6 | Silesia | 12/12 | 12/12 | 1.438542 | 1.880634 | 0.7649× |
| 12 | Fixtures | 65/81 | 68/81 | 0.349429 | 0.486440 | 0.7183× |
| 12 | Silesia | 11/12 | 11/12 | 27.932937 | 33.506648 | 0.8337× |

Level 12 x-ray ran in 344.711 ms versus 344.610 ms for libdeflate, a 0.101 ms loss (0.029%). The previous Mech archive ran it in 351.342 ms. The new package saved 6.631 ms and left x-ray as the sole Level 12 Silesia loss in this pass. The separate paired warmup screen used the same program objects and found an x-ray win in three of four timed pairs. [Paired timing pass](../README.md)

All Level 12 streams and all Level 6 Silesia streams matched the libdeflate output byte for byte. Level 6 fixtures retained 74 byte-identical results and seven smaller streams.

The Level 12 sampler on random-256 located 117 samples zeroing backing and 99 in mapping and unmapping it. The encoder still initializes a 512 KiB match table for the 256-byte input. The Level 6 sampler on the 1 KiB Reymont prefix concentrated in the generated encoder and its search and tally phases. The sampling driver invoked and checked each stream before collecting stacks. [Short-fixture sample counts](checks/short-fixture-samples.json)

## Rebuild

Check out the recorded compiler revision. Build and run the ordinary library recipe in an empty output directory.

```sh
cargo +nightly-2026-03-03 build --release --locked --offline -p mech \
  --no-default-features --features full_compiler,cranelift_build --bin mech
bash libraries/mechdeflate/build-two-level.sh target/release/mech dist/mechdeflate
```

The archive includes the saved compiler configurations, profiles, finite limits, inputs used by the compiler, runtime recipe and checked reports. The public comparison uses the existing frozen fixture and corpus references. [Compiler identity](compiler.revision) · [Manifest](manifest.json) · [Build receipts](build) · [Timing replay](../../../replay)
