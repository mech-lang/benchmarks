# Level 6 window producer transfer on Apple M1

This is an isolated equivalence check for the three producers in the [historical Level 6 worker](../checked-window-products/diagnosis/dispatch.json). It has no public encoder or elapsed-time result. The [current two-level release](../checked-prefix-masks/README.md) still runs the serial large-input path.

The [per-invocation scheduler](windows.rs) uses three workers and eight-page stripes. It claims 28,312,320 bytes from the managed budget before allocating the 48-slot ring and the three numeric scratch areas. Each slot holds 69,634 words. Acquiring a page verifies the input address, logical end, page range and generation. The callback borrows the page only while that generation is protected. A page miss returns immediately. On exit the scope closes the workers and joins them before releasing the allocation. The storage claim covers the ring and numeric scratch. Thread creation, worker stack and total work still require separate accounting for production.

The [test](check.rs) waited for every eligible page to compare every word with the [recovered original page builder](restore-oracle.py). All 12,906 pages across [12 pinned files](corpus.json) matched. The oracle retains at most one stripe at a time. Additional tests cover the size cutoff, a one-byte reservation shortfall, early return, concurrent calls over different inputs, a shorter view at the same address, out-of-range and retired pages, and full release of the managed reservation.

[Observed rows](all-pages.log) give the backing bytes, page words and two boundary page counts on the first line. Each following line gives the file name, input length and pages compared.

Both schedulers use the same three newly compiled Cranelift callbacks. The [input hashes](kernels.sha256) for the selective scan and rebase match the [recovered sources](../checked-window-products/diagnosis/kernel-identities.json). The refill uses the earlier vector Cranelift implementation. The historical final worker used an assembly refill. This comparison isolates scheduler behavior. It cannot establish equivalence to that refill, validate consumer decisions or certify a public invocation.

## Replay

Use the pinned arm64 compiler checkout [14284ebc0c8b](https://github.com/mech-lang/mech/commit/14284ebc0c8b9117a708b846436685061f83d6ee) and nightly-2026-03-03. Run the command below from this directory with absolute paths and a fresh output directory. The input archive is `experiments/mech/mechdeflate-cranelift-v1/level6-m1/quality-fixtures/silesia-throughput/search-diagnostics/token-packets/rebuild-inputs.tar.gz`. The script verifies its digest, compiles the three callbacks from source, runs the comparisons and checks the saved rows. To reuse an existing compatible build, set `CORE_DEPS` to the release dependencies directory containing the single corresponding mech-core rlib.

```sh
bash replay.sh "$COMPILER" "$INPUT_ARCHIVE" "$SILESIA" "$FRESH_OUTPUT"
```
