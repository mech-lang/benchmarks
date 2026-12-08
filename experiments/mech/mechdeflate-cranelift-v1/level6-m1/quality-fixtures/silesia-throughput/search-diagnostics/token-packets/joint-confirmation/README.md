# Simultaneous Level 6 confirmation on Apple M1

The combined comparison confirms **81/81 fixtures and 12/12 Silesia files** in both traversal orders at **95.07% simultaneous confidence**.

The original sweep left the forward traversal of prefix-natural-8192 unresolved. This follow-up used the same Mech and libdeflate workers, dynamic libraries, fixture inventory, warmups, and balanced actor orders. Each fresh session ran the full forward fixture traversal and started fresh worker processes. The plan fixed the 64 sessions, independently randomized the initial actor slots, and set the confidence calculation before timing. All observations are included.

| 8 KiB fixture, forward | Median Mech/libdeflate | Interval | Sessions won |
| --- | ---: | --- | ---: |
| First sweep | 0.92384× | 0.85869× to 1.01894× | 17/21 |
| Fresh confirmation | 0.94809× | 0.87091× to 0.95796× | 57/64 |

The follow-up median times were 52.14 µs for Mech and 56.35 µs for libdeflate. The paired ratio uses the geometric mean from the two actor orders in each session.

The combined analysis uses 185 intervals from the original sweep and the follow-up interval above. The original set spends at most 4.11530% noncoverage probability. The new two-sided sign interval spends at most 0.81469%. The sum is below 5%. This union bound covers the original and follow-up intervals together under the paired-session sampling assumptions.

Fixture verification matched all 81 previously recorded streams, including the seven smaller than libdeflate. The original Silesia run verified 12 byte-identical streams.

[Original sweep and rebuild evidence](../README.md) · [Frozen follow-up plan](plan.json) · [All follow-up measurements](measurements.jsonl.gz) · [Follow-up scores](summary.json) · [Verified streams](verified.json)

Recompute the result from this directory with the recorded observations.

    python3 -B confirm-joint.py analyze .. .
