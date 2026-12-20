# Instruction sampling for the nine short losses

Use the [check18 control](../fixture-check/BUILD-18.md) that keeps the original header. Link its checked archive, header and peer objects with the existing matched sampling driver. The diagnostic [script](sample.py) changes only the inner batch count, corresponding total-byte check and call counter. A batch now holds 512 complete calls between timer reads. Keep 12,000 main-thread instruction samples per short fixture, including the three eight-byte cases at Level 6. Check the pinned output on both sides of each profile. Keep all addresses, unresolved symbols and worker hashes. Attribute offsets to stages in the linked code to decide where to investigate. The diagnostic signal thread and biased instruction samples preclude a latency or speed claim.

```sh
python3 -B sample.py link "$NEW_BINARY" "$PACKAGE" "$PEER"
# Commit the plan and pin before sampling.
python3 -B sample.py collect "$NEW_BINARY" "$FIXTURES" "$NEW_DIRECTORY"
```
