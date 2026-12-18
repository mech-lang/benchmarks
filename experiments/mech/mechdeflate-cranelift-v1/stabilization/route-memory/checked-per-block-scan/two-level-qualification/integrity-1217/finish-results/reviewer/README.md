# Independent challenge for the two-level M1 candidate

Compare the freeze hash with the independently received digest. Confirm the exact compiler, archive, worker IDs and evaluation plan before drawing seeds. The candidate uses Mech commit 83ac87b6895ab442aeb1634529c5d3f3d9a7a328 and benchmarks commit 358964e12fb154b75bcf5fa92ab273cdb0eeca4f. The two-level archive SHA-256 is cca8296c01ea41697b2b5eedd5ce626e1ccd96df1c1a06b2b7bb22445ae0c247. The digest of freeze.json is 07b67bcd5671bb79315e7ed66f2a864810467156c552f14c8e12fa3c68c8aa72.

Use a clean copy of the recorded benchmarks revision and Python 3.14. Pick previously unused, distinct, shareable full files of 1,050,000 to 67,108,864 bytes. Put them in a private directory with no other entries. Run this once from the directory containing this note, with an absolute path for a new manifest outside the files directory.

~~~bash
bash reviewer-draw "$BENCHMARKS" "$INDEPENDENT_FREEZE_SHA" "$FILES" "$MANIFEST"
~~~

Preserve the selected directory and all file names. Retain the manifest and send its printed digest separately from the manifest and the unchanged files. Do not select seeds by trying the candidate. Any candidate change retires this draw. The reference encoder must produce its own pinned answers before the implementation team runs the candidate.

See [the plan](PLAN.md) and the detailed matched/README.md in the recorded benchmarks revision. The implementation team must keep every miss, split and unresolved result. This packet provides the immutable inputs to the draw. Confirmation requires a completed independent run.
