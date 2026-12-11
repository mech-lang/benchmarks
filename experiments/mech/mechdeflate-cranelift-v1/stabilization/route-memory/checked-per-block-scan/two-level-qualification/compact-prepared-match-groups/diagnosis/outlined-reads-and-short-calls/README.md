# Outlined reads and short public calls on M1

The comparison uses the two-level static archive built at `f1074d988db56e5a23c5e3a47ae6677b835f093f`. Both diagnostic links enter the public C11 API and use the same pinned libdeflate. Each link has a correctness warmup and two timed calls per fixture. X-ray has four timed calls. The links and implementation order alternate. Every stream matches its frozen Mech bytes and independently inflates. The archived observations retain every call and both elapsed and thread CPU time. The win counts use the median elapsed time per fixture.

| Candidate | Level | Archive fixture wins | Candidate fixture wins | Archive Mech / libdeflate on x-ray | Candidate Mech / libdeflate on x-ray |
| --- | ---: | ---: | ---: | ---: | ---: |
| Carry exact append count and rebind exact read selector | 12 | 75/81 | 72/81 | 352.881 / 345.765 ms | 351.332 / 345.711 ms |
| Earlier zero-page reservation for private halfwords | 6 | 74/81 | 63/81 | | |
| Earlier zero-page reservation for private halfwords | 12 | 74/81 | 57/81 | 350.912 / 345.179 ms | 351.566 / 345.323 ms |

The compiler dropped several exact append counts from the outlined local IR. Carrying the proven constant across the boundary resolved the store binding. The Level 12 object was byte-identical to the archive because the affected regions still lacked indexed read bindings. Rebinding a selector only after it matched the original certified formula restored the historical continuation at header 8603. The selected continuation still checked the load width, current address and initialized bound. Three other historical headers still declined their read binding. The recovered helper reduced the paired x-ray median by 1.549 ms and left it 1.63% above libdeflate. The fixture count fell by three.

The Apple sampler attributed 120 samples on Level 12 random-1024 to zeroing, 48 to unmapping and 12 to mapping. On Level 6 natural-4096, 64 were in zeroing and 256 in the main match-search phase. The sample driver repeatedly enters the same public compressor with the verified input and prefix. These samples locate work under observation and do not measure the speed margin. The runtime candidate used the existing 16-page reservation threshold for private halfword rows. It passed the public consumer's work and backing boundaries and lost fixture wins at both levels.

Two other screens stopped at checked admission. Direct predecessor loads in the Level 6 medium matcher changed a nested Tail pattern needed by the proof. The Level 12 paired cost continuation changed the phase's shape. With that phase's saved layout and register weights removed, the verifier still found two activations of one source scope on a path. Neither candidate produced a measured object.

The published archive remains the comparison baseline. These runs cover the 81 fixtures and x-ray. The published full Silesia results remain the source for the other 11 files.

- [Build and object identities](identities.json)
- [Compiler decisions](compiler-decisions.txt)
- [Short-call sample counts](profiles.json)
- [Level 12 continuation comparison](level12-outlined-read.json.gz)
- [Level 6 halfword allocation comparison](level6-halfword-pages.json.gz)
- [Level 12 halfword allocation comparison](level12-halfword-pages.json.gz)
- [Halfword allocation consumer](halfword-pages-consumer.txt)

The [comparison runner](compare.py) takes the frozen-stream directory, restored reference tree, baseline driver, candidate driver, new output directory, level and optional suite or fixture names. Link [paired-driver.c](paired-driver.c) to the public fixture driver, pinned reference objects and the archive. For the continuation link, supply the checked Level 12 object before the archive. For the halfword allocation link, use the archive's two program objects and allocator with the rebuilt runtime generated from the same C11 binding.
