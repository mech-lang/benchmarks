# Reused-call profile of the 128 to 8,192 byte losses

Link the existing matched diagnostic and the [tuned candidate 12](../../native12.json) without changing its machine code. Pin both before sampling. Collect 12,000 main-thread instruction addresses per input. At Level 6 take the 128-byte biased, 1,024-byte periodic, 1,024-byte Reymont and 4,096- and 8,192-byte natural fixtures. At Level 12 take the 1,024-byte natural and Reymont fixtures. These last two fixtures may have identical input hashes. Keep both observations. Check both output hashes against the published bytes and save unresolved samples. Use symbol attribution and instruction offsets only to identify costs, never to make timing or admission decisions. No work or memory limit, generated code or consumer timer changes here.

```sh
python3 -B sample.py link "$NEW_BINARY" "$PACKAGE" "$PEER"
python3 -B sample.py collect "$NEW_BINARY" "$FIXTURES" "$NEW_DIRECTORY"
```
