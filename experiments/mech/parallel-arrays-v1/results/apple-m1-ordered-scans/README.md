# Quickhull and N-body on the Apple M1

We kept the [earlier inputs, programs and timing boundaries](../apple-m1-baselines/README.md).
The tables show mean elapsed seconds. A ratio below 1 means Mech took
less time. Each table also compares the new Mech mean with the earlier
control to show how much changes in the control time affect the ratio.

## Quickhull

[Measured calls and hashes](quickhull.json) · [Source template](../../quickhull-framed.mec) · [Comparison driver](../../hull_order_check.py)

| Points | Vertices | Prior Mech s | Mech s | Speedup | PBBS s | Mech / PBBS | Mech / earlier PBBS |
|---|---:|---:|---:|---:|---:|---:|---:|
| circle | 1,681 | 8.293 | 1.841 | 4.50× | 2.347 | 0.784× | 0.662× |
| rectangle | 49 | 5.328 | 1.286 | 4.14× | 1.512 | 0.850× | 0.684× |
| quadratic | 548,157 | 110.118 | 22.695 | 4.85× | 26.003 | 0.873× | 0.888× |

Each input contains 100 million points. Both programs used one worker.
We ran the archived PBBS executable followed by Mech, then Mech followed
by PBBS. Each fresh process loaded the same input, warmed up once and
timed two calls. The table includes all four timed calls per program.
The complete sequence of returned vertex indices matched the earlier
PBBS output in every timed call. Peak live array payload in Mech was
unchanged on all three inputs. Even the slowest timed Mech call for
each point set beat the fastest timed PBBS call for that set.

The original code repeatedly checked and loaded fixed edge coordinates
while filtering indices and choosing pivots. The compact compiler now
reuses fixed rows and their differences across the scan. It checks one
row address per candidate, preserves the predicate and tie rule, and
writes retained indices into available space in the existing builder.
Growth and failed checks return to the ordinary path. In the unchanged
16-level program the compiler identified 35 filters, 17 index reductions
and one lexicographic bounds scan. Compilation of the original and
decoded artifacts gave byte-identical native objects.

## N-body

[Measured calls and hashes](nbody.json) · [Source](../../nbody-openmp.mec) · [Comparison driver](../../baseline_cpu.py)

| Bodies | Prior Mech s | Mech s | Speedup | Strict C s | Mech / strict | Fast C s | Mech / fast | Mech / earlier fast | Fast C result |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| 1,000 | 34.808 | 24.663 | 1.41× | 44.109 | 0.559× | 28.022 | 0.880× | 0.902× | timing only |
| 10,000 | 30.177 | 21.871 | 1.38× | 41.195 | 0.531× | 23.949 | 0.913× | 0.915× | timing only |
| 100,000 | 30.390 | 21.019 | 1.45× | 41.069 | 0.512× | 23.410 | 0.898× | 0.891× | within tolerance |

Each size represents 100 billion directed interactions per call. The
1,000-, 10,000- and 100,000-body simulations take 100,000, 1,000 and
10 steps respectively. All use four workers. We ran fast C, Mech, Mech,
fast C, then strict C twice, with a new process and the original initial
conditions for every call. These are cold calls. The Mech times include
scratch allocation, worker startup and synchronization.

The previous compiler already used SIMD square roots and divisions. It
evaluated each direction of a pair separately. For the same finite
weight on every row, reversing a difference negates the contribution
and leaves the distance unchanged. The compiler checks this expression
in the graph and validates weights and coordinate bounds for each step.
It shares pair calculations and keeps the original additions in order
for each destination. It retains the ordinary stream for other inputs
and uses the same compiled update expression in both paths. Both the
ordinary reduction and the pointwise update objects match the earlier
compiler byte for byte. The new vector loop handles a two-by-two group
with two FP64 vector square roots and six vector divides. Away from the
diagonal this supplies eight directed interactions. The ordinary stream
needs four vector square roots and twelve divides for eight interactions.

The strict and fast C executables have the same hashes as in the earlier
study. The fast C build permits reciprocal substitution and reassociation.
Its trajectories for 1,000 and 10,000 bodies differ from the strict
result, so the speed comparisons in those columns are timing only.
The 100,000-body fast C result differs by at most 2.39 × 10⁻¹⁸.
At all three sizes, the final Mech coordinates matched strict C and
the earlier Mech output bit for bit.

## Additional checks

The [control runner](../../scan_controls.py) compares full outputs
byte for byte and records [input and output hashes](controls.json).
All 65 additional hulls matched the previous Mech executable. Cases
include coincident points, straight lines, small grids with ties,
wide integer coordinates and curves. All 66 additional position arrays
matched the earlier compiler running on one worker. These cases cover
one to four workers, signed zeros, nonuniform and negative weights,
a partial tile, zero steps and guards that fail on later steps.

## Reproducing the comparison

The compiler commits were `925ab18964` for Quickhull and `b9f8a2cb95`
for N-body on `codex/parallel-array-languages`. The additional position
checks use the earlier `97b4da4b4f` driver. Follow the
[baseline build instructions](../apple-m1-baselines/README.md#reproduction)
for the pinned upstream tree and release builds. Keep the earlier
Quickhull directory with its `hull`, `worker` and the three point files.
From the experiment directory, use separate output directories for new
measurements and the earlier baselines.

```sh
python3 hull_order_check.py --mech "$mech" --pbbs "$earlier/quickhull/hull" \
  --inputs "$earlier/quickhull" --work "$work"
python3 baseline_cpu.py --cfal "$cfal" --mech "$mech" --kernel nbody \
  --samples 2 --work "$work"
python3 scan_controls.py --old-hull "$earlier/quickhull/worker" \
  --hull "$work/quickhull/worker" --old-driver "$previous_driver" \
  --driver "$mech/target/release/examples/fused_qualification" --output "$work/controls.json"
python3 scan_report.py
```

The last command checks the archived measurements and regenerates the
tables above. The comparison rejects different inputs, changed hull
order, missing samples or mismatched strict outputs.
