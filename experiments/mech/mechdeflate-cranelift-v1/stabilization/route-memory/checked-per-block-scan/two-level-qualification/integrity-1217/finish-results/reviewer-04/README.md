# Independent challenge for the M1 candidate 04

Compare the freeze hash with the independently received digest. Confirm the exact compiler, archive, worker IDs and evaluation plan before drawing seeds. The candidate uses Mech commit b61861e727b2259af8b73b4e7a6768d4d319e1ff and benchmarks commit 358964e12fb154b75bcf5fa92ab273cdb0eeca4f. The two-level archive SHA-256 is 509ea9b2a34d1dd739431d42ac65291da8a05fee81a2b3409ea967f74f2f70c2. The digest of freeze.json is 8d09269b71d94cc25d016eae08a56fc3e792f98b82199a2310bd2c9888cd657e.

Use a clean copy of the recorded benchmarks revision and Python 3.14. Pick previously unused, distinct, shareable full files of 1,050,000 to 67,108,864 bytes. Put them in a private directory with no other entries. Run this once from the directory containing this note, with an absolute path for a new manifest outside the files directory.

~~~bash
bash reviewer-draw "$BENCHMARKS" "$INDEPENDENT_FREEZE_SHA" "$FILES" "$MANIFEST"
~~~

Preserve the selected directory and all file names. Retain the manifest and send its printed digest separately from the manifest and the unchanged files. Do not select seeds by trying the candidate. Any candidate change retires this draw. The reference encoder must produce its own pinned answers before the implementation team runs the candidate.

See [the plan](PLAN.md) and the detailed matched/README.md in the recorded benchmarks revision. The implementation team must keep every miss, split and unresolved result. This packet provides the immutable inputs to the draw. Confirmation requires a completed independent run.

## Measurement commitments before collection

This snapshot records the protocol and candidate identity for the 18 December 2026 attempt. Earlier challenges cannot be reused. The following SHA-256 digests identify the separate evaluations of already exposed data.

* Compiler binary `4cf5b2385f067ec4da791fd268856411c6a49b77d53c20f4a66179593604b78d`
* Known matched plan `3fb4d98d68a3164e7a8c12d153790b7e86e79d7257195a97af200059edee7641`
* Original public plan `f5b6aecfa2e9d4ec880daac5df64a9689a32c3f81d313881710e76a224232b30`
