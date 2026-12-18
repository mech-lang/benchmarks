# Independent stream replay

Run `python3 -B historical.py` and `python3 -OB test_historical.py` here in addition
to `bash ../parity/replay.sh`. The archive is pinned before extraction. The tests
edit extracted records directly. Both sides agreeing on a wrong answer fails.

The published table follows the original 81 fixture and 12 corpus entries in
order, alternating levels. Its sizes and capacities come from the staged
fixture descriptors and the original corpus rule. Input, prefix and per-actor
body hashes and lengths are from the independent review's published table.
At Level 6 seven valid outputs differ between actors.

The generated table adds individual lengths to the reviewer’s
`generated-reference.csv` (SHA-256
`e1af2363fafef053ee36071227b2ca0edfc742630242a4ec5660c6d2e34feaca`).
The original reference executable
`e3048ae1015b0aed6d69880831ca89d5e03f2b60d046663b99e8c599336266d8`
was rerun with the two historical seeds. All 830 responses passed raw
inflation, exact end and independent digest checks. The consumer validates
and strips its fixed five-byte prefix (00 ca fe ff 37). The response pins
cover every little-endian 32-bit length followed by the body bytes.

The older records omit some capacities, per-call lengths and raw bodies.
The input descriptions reconstruct expected properties. They cannot
retrospectively establish the capacities passed by an earlier worker.
Keep the original release rejection and individual-call results separate.
