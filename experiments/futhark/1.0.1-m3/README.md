# Futhark 1.0.1 on Apple M3

The December 24, 2026 run covers nine Benchmarks Game workloads on the Apple M3. The eight previously eligible workloads and the faster K-nucleotide program use the Futhark multicore CPU backend with eight workers. The first K-nucleotide program uses the single-threaded C backend. Both use the same generic C adapter for input and output. The clock includes startup, input, computation, output and shutdown. Compilation and output checks occur outside the clock.

[Performance candidates](fast.json) · [Compact programs](compact.json) · [K-nucleotide](knucleotide-full.json) · [Batched K-nucleotide](knucleotide-batched.json) · [Validation](verify.py) · [Original program keys](selection.json)

The runner alternates traversal order and checks AC power and Low Power Mode before and after each launch. All 54 full-size outputs match the workload reference hashes. All applicable bounded cases passed, including the seven invalid reverse-complement inputs. The benchmark executable uses the same fixed CPU target and floating-point contract setting as the earlier Futhark suite. Each median includes all three launches.

## Results

The fastest measured Futhark 1.0.1 program for each workload is shown below. Each program has three full-process samples. The earlier Futhark 0.27.1 results remain in the catalog.

| Workload | Program | Median (s) |
| --- | --- | ---: |
| Fannkuch-redux | [fannkuchredux-buffered](sources/fannkuchredux-buffered.fut) | 5.790341 |
| FASTA | [fasta-optimized](sources/fasta-optimized.fut) | 0.987191 |
| K-nucleotide | [knucleotide-batched](sources/knucleotide-batched.fut) | 6.198959 |
| Mandelbrot | [mandelbrot-optimized](sources/mandelbrot-optimized.fut) | 0.871039 |
| N-body | [nbody-optimized](sources/nbody-optimized.fut) | 1.081914 |
| Pi digits | [pidigits-optimized](sources/pidigits-optimized.fut) | 3.145522 |
| Regex-redux | [regexredux](sources/regexredux.fut) | 2.623466 |
| Reverse complement | [revcomp-optimized](sources/revcomp-optimized.fut) | 0.438677 |
| Spectral norm | [spectralnorm-optimized](sources/spectralnorm-optimized.fut) | 0.132706 |

The [original K-nucleotide program](sources/knucleotide-8.fut) ran in 619.630913 s, 614.111458 s and 618.444411 s. The batched program ran in 6.178169 s, 6.297688 s and 6.198959 s. All six outputs matched the same 259-byte reference. The median improved by 99.77×.

## Changes from Futhark 0.27.1

- Fannkuch handles the empty permutation. The buffered and compact variants reuse a scratch array, keep the permutation in bytes, and give the eight workers 128 rank ranges. Each rank still contributes its actual flip count. The earlier [compact attempt](compact-timeout.json) reached the 180-second limit before producing output. The final compact variant uses 35 lines.
- Mandelbrot guards the stride for a zero-sized image. Every nonempty image uses the same row packing and escape test.
- Pi digits copies the output array before updating the next digit, satisfying the new alias check. The limb arithmetic and exact quotient corrections remain in Futhark.
- Regex redux declares the sizes of the recursive matcher arguments explicitly.
- Reverse complement handles CR, LF, CRLF, comments and unterminated headers. It checks the IUPAC alphabet before writing each reversed record. The faster source scans for header and comment positions in bounded blocks.
- FASTA, N-body and spectral norm retain the earlier computation.

## Build

The compiler is [Futhark 1.0.1](https://github.com/diku-dk/futhark/tree/d0da31fa3fa0bcec430842b47cf7240692ac61c3). The [build patch](compiler-build.patch) removes a GHC optimization flag unsupported by GHC 9.10.3. No Haskell source changes were needed. Cabal 3.18.1.0 used the index state in the release project. The emitted C code was compiled with Homebrew Clang 22.1.8, `-O3 -mcpu=apple-m3 -ffp-contract=off`.

The saved controller and build scripts use the original machine paths. A replay needs a checkout of this repository and the pinned large and regex FASTA inputs. The two input hashes are in the measurement files. For an independent build, apply the patch to the compiler checkout, then run the following from that checkout with Homebrew libffi installed.

```sh
CPATH=/opt/homebrew/opt/libffi/include LIBRARY_PATH=/opt/homebrew/opt/libffi/lib \
  cabal build exe:futhark --disable-documentation --disable-library-profiling \
  --disable-executable-profiling --disable-shared --disable-library-for-ghci \
  --disable-optimization -j5 --ghc-options=-j2
```

The recorded program commands use `$WORK` for the directory containing the sources, adapter and compiler checkout. Substitute the local repository and input paths in the saved scripts. From the packet directory, run the commands below with a fresh `build` directory, `futhark` pointing to the executable reported by `cabal list-bin exe:futhark --disable-optimization`, and the two FASTA inputs available as `large/stdout.bin` and `regex/stdout.bin` under the input directory. The build scripts check the bounded corpus before timing. The controllers take an exclusive timing lock.

```sh
export PYTHONPATH=../../../tools/qualification
set -e
fast="fannkuchredux-optimized fasta-optimized mandelbrot-optimized nbody-optimized pidigits-optimized regexredux revcomp-optimized spectralnorm-optimized fannkuchredux-buffered"
compact="fasta-compact mandelbrot nbody regexredux-compact revcomp-compact spectralnorm fannkuchredux-compact"
python3 probe.py ./futhark build $fast $compact knucleotide-batched
python3 probe_c.py ./futhark build knucleotide-8
python3 pilot.py replay/fast.json 3 $fast
python3 pilot.py replay/compact.json 3 $compact
python3 knucleotide_run.py replay/knucleotide-full.json 3 knucleotide-8
python3 knucleotide_multi.py replay/knucleotide-batched.json 3 knucleotide-batched
```

To check the stored timings and source identities without executing the benchmarks, run `python3 experiments/futhark/1.0.1-m3/verify.py` from the repository root.

## Binary trees

Both CPU backends allocate a temporary node, copy it into a flat array and release it within the construction loop. The [C](c-lifetime.txt) and [multicore](multicore-lifetime.txt) probes use the same [non-inlined constructor](../../../archive/compiler/futhark-allocation/20261010/probes/node-noinline.fut). The [recursive type](recursive-type.log) and [allocator](foreign-allocator.log) probes fail type checking. The task requires each node to remain allocated through construction and traversal.

## K-nucleotide

The [batched version](sources/knucleotide-batched.fut) assigns ranges of 8,192 consecutive window starts to the multicore backend. Each range starts with an empty DIKU table. The first 16 windows initialize it and the remaining windows grow it. The same rolling two-bit encoding supplies one key and a count of one per window. The library's `insert_with` calls `adjust`, which looks up the slot for every key and accumulates counts with `reduce_by_index` in the hash table. Each width processes every overlapping window before the requested counts are read and combined.

The [optimization measurements](knucleotide-optimization.json) include a three-second profile of the earlier program with FASTA N = 500,000. The allocator was at the top of 1,181 of 2,336 sampled stacks. Batching reduces repeated allocation and rehashing. Full-input screening took 8.984 s with two equal batches of 16,384 windows, 6.870 s with a small first batch and 8,192-window ranges, and 6.289 s with rolling keys at that size. Switching from DIKU's static key to its seeded 64-bit key took 6.162 s. The final three measurements use the latter algorithm. The changes combine batching, key encoding and parallelism.

The [single-table prototype](sources/knucleotide.fut) uses DIKU's external linear hash map at the [pinned revision](dependencies.json). It starts empty, updates each overlapping window individually, and completes all seven widths. The earlier [eligibility review](../library-map-review-v1/README.md) excludes the suite's custom table. The new library rebuilds storage when inserting and scans the values when updating. It passed all 14 bounded cases and reached the 45-second diagnostic limit at FASTA N = 10,000.

The [partitioned program](sources/knucleotide-8.fut) uses the same library. Each range of eight consecutive window starts has its own table. Its input extends through the last window, so a substring crossing a range boundary is counted once at its starting position. Each table begins empty. For every window the code looks up the key and either inserts a count of one or updates the previous count. Only after counting all windows does the program read the requested counts and sum the partial results. No application code implements probing or rehashing.

The [diagnostics](knucleotide-diagnostics.json) compare the original multicore code, sequential work inside parallel ranges, and Futhark's single-threaded C backend with 8, 16, 32 or 64 starts per range. All six variants passed the 14 bounded cases and produced identical output hashes at N = 10,000 and N = 100,000. At the latter size the 8-start C variant took 2.479 s, ahead of the 16-start variant at 2.917 s. The 64-start multicore version took 31.988 s. These are single diagnostic runs. The full workload uses the 8-start version, with N = 25,000,000 and 125 million bases in the third FASTA record. Both backends compile Futhark source through the same C adapter.

The released package tag 0.10.15 failed Futhark 1.0.1's liftedness check. The compiler accepted the unmodified DIKU containers revision f304122 and the transitive imports recorded here. The recorded source hashes cover the checked-out packages, including files outside the import closure. The source bundle retains the imported files and their license notices. The package's generic hash table and other support code are recorded separately from the application line count.
