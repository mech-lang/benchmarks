# Source map for the qualified Level 6 binary

Source locations were emitted with the qualified Cranelift optimizations
enabled. The generated object and linked executable both reproduced
their qualified files byte for byte. The source map and the following
samples therefore refer to the same machine code as the timing run.

Every Silesia file reported a leading compact-entry offset at a reload
of the same stack slot. The entry computes and saves the input length
minus four there. One site reloads it before testing the query word
window. The other reloads it before the candidate prefix read.
Instruction neighborhoods in the archive identify both bounds
comparisons, the saved length and their source operations.

The earlier diagnostic source-location option disabled some compiler
optimizations. Its suffix-state comparisons describe that diagnostic
binary. The present samples highlight the word-window bounds and
reloads in the qualified binary. The one-second samples show reported
instruction offsets and grouped frame counts. They serve as a locator
for the source checks.

[Object and worker identities, source ranges, and 12 sample records](observations.json.gz) ·
[Compiler patch](passive-source-locations.patch) ·
[Sample locator](locate-samples.py) · [Sampling driver](sample-worker.py) ·
[Qualified timings](../../window-suffix-monotone/README.md)
