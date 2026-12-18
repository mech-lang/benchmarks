# Validate before starting deferred worker groups

The earlier activity log reports workers with zero usable probes. The first-access trace confirms that on all 56 starts in the deferred range the first page requested was below the first publishable page. Some calls have later eligible accesses, so startup at the first eligible page can also reduce useful overlap.

Change only the order of the existing bounds test and deferred launch. Reject a page outside the producer domain without creating any threads or reserving storage. Requests outside the range where alternate routes exist keep the eager startup policy. The request for an eligible page still permits the same nonblocking fallback. Test early, one-past, maximum and subsequent valid indices, plus denial, retry and existing worker regressions.

Use the same two 249-case crossover orders, context policies and role rotations as the separate full-stripe trial. Keep their raw results distinct. Compare the two identical base arms as an additional control. Verify the same frozen objects, unchanged published streams, budgets and exact output bytes. Preserve regressions in every group. Inspect both the mixed case and other producer workloads including the size sweep. Do not choose a workload-dependent arm, exclude weak rows or substitute this for new formal qualification.
