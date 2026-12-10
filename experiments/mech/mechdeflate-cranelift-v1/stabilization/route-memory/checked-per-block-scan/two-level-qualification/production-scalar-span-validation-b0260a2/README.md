# Retained checks and selected append diagnostics

The standard M1 executable from `be0a2f0` passed 142 maintained local checks. All 12 produced v8 object digests match the sealed references. The test counts, raw logs, and exact CLI identity are under `standard-be0a2f0`.

The later scalar-read and span-owner implementation passed 73 checked-entry tests in the focused diagnostic. The exact reduced scan got past its prior scalar read and reached the allocation owner check. The reduced stored writer passed the scoped span transfer and its guarded uniqueness read, then reached a separate unmatched owner effect from an earlier byte append.

The diagnostic checks and the standard M1 checks use separate executables. No production package or archive-bound samples were produced.
