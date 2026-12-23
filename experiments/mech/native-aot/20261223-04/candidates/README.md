# Matrix and coordinate representation candidates

[Compiler revision](https://github.com/mech-lang/mech/tree/92bff862bfd813ea26a3505532c8268d86925133) · [Build commands and hashes](build.json) · [Compiler validation](validation.json)

These candidates are excluded from rankings. The Apple M3 was on battery power at 1–2%, and times varied substantially during the trials. These observations do not establish a performance improvement.

The matrix compiler proves whether the second difference of an admitted exact integer polynomial is constant across both indices before sharing it across independent rows. Unsupported expressions retain the per-row calculation. The runtime accepts groups of sixteen and aligns non-final worker chunks to all supported row-group sizes. Floating-point additions within each row retain source order.

[Spectral Norm observations](spectralnorm.json) cover eight, twelve and sixteen independent rows, with several column-unrolling settings. Every candidate passed seven bounded cases and seven full-size output checks.

The two N-body sources store positions relative to the Sun while retaining absolute velocities and all ten pair interactions. [Sun frame](sun-frame.mec) forms each relative displacement before squaring it. [Sun square](sun-square.mec) squares the four Sun-relative positions directly for the distance calculation. Both passed six bounded cases and five complete 50-million-step output checks. Their [observations](nbody.json) do not justify selecting them over the existing source.

The generic fixed-shape compiler now lowers checked static rectangular selections, preserving axis order and repeated indices. Regression tests compare unrelated selections with resident execution. The fixed-shape tests passed 23 cases. Sequence admission passed 12 cases both with default settings and with sixteen-row kernels. Two numeric test functions compare exact results bit for bit across grouping, unrolling, remainder and guarded-fallback cases.

[Worker-count observations](workers.json) compare four, six and eight Rayon workers on the existing Fannkuch Redux executable. The interrupted run contains two completed observations per setting. Nine bounded cases passed for each setting. It provides no basis for changing the default worker count.

All observations include whole-process startup and shutdown. Each process ran alone under the shared timing lock. Outputs were written to fresh regular files and verified before an observation was retained.

## Static loop comparison

The [assembly counts](assembly.json) identify the four full column loops by their backward branches and SIMD divisions. Each two-lane division contributes two output terms. Counts include the loop branch, but exclude setup, guarded fallback and partial groups. They describe generated instructions rather than executed CPU instructions or elapsed time.

| Kernel | Instructions per loop | Output terms per loop | Instructions per term | Stack accesses within loop |
| --- | ---: | ---: | ---: | ---: |
| Previous twelve rows, unroll four | 107 | 48 | 2.229 | 0 |
| Shared difference, twelve rows, unroll four | 107 | 48 | 2.229 | 0 |
| Shared difference, sixteen rows, unroll four | 139 | 64 | 2.172 | 0 |

The wider group reduces loop instructions per term by 2.57% and has no stack loads or stores in these full column loops. Its actual runtime remains unqualified. The sixteen-row variant is retained for a matched timing run under stable conditions.
