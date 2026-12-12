# Checked parallel index for Level 6

The compiler proved the index's original byte loan, initialized halfword row and epoch rebase. The
selected object binds the two private Cranelift callbacks to the same activation. The worker runtime
reconstructs the preceding epoch, fills disjoint output stripes and releases its backing claim
before the original encoder resumes. The original serial loop handles an unavailable workspace.

A linked C11 diagnostic compared the serial and striped objects with the same runtime and allocator on
M1. Each selected fixture ran in all six actor orders and in both traversal directions. Every stream
matched its frozen output and independently inflated. Each number below is a geometric mean of the
paired runtime ratios to pinned libdeflate.

| Fixture | Serial forward | Striped forward | Serial reverse | Striped reverse |
| --- | ---: | ---: | ---: | ---: |
| prefix-natural-8192 | 0.9422× | 0.9782× | 1.0214× | 1.0142× |
| prefix-natural-262144 | 0.9971× | 0.9505× | 0.9977× | 0.9418× |
| prefix-natural-1048576 | 1.0098× | 0.9508× | 1.0273× | 0.9548× |
| prefix-random-262144 | 0.1136× | 0.1123× | 0.1132× | 0.1127× |
| prefix-random-1048576 | 0.1071× | 0.1068× | 0.1073× | 0.1067× |
| prefix-periodic-1048576 | 0.1705× | 0.1454× | 0.1703× | 0.1464× |
| prefix-repeated-1048576 | 0.1692× | 0.1708× | 0.1673× | 0.1707× |

The 1 MiB natural input took 12.238 ms from the striped build in each direction, versus
12.895 and 12.849 ms from libdeflate. The striped build gained this fixture in both directions.
The 8 KiB natural fixture still split between the two orders. It uses the existing medium-input route.

The diagnostic used a finite 96 KiB compile-time stack ceiling. The verifier charged 86,224 bytes
with a fixed bound for the callback frame. The [staged patch](striped-index.patch.gz) is layered
on the [scaled source patch](../standard-two-level-archive-m1/scaled-addresses.patch.gz).
It charges the actual selected callback frames with the existing prepared-call allowance, and
uses the standard 64 KiB ceiling in the package build. The standard package still needs its
own verification and timing pass.

[Forward observations](forward.json) · [Reverse observations](reverse.json) ·
[Frozen output checks](verified.json) · [Compiler proof](diagnostic-compiler-report.json.gz) ·
[Exact diagnostic object](diagnostic-level6.o.gz) · [Object and input digests](diagnostic-identities.json)
