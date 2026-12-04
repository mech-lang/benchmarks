# Checked collection composition on M1

All eight v6 programs executed from source and decoded bytecode at the tested compiler. Each form passed 32 normal calls, five native failure and recovery cases, a skipped invalid child range, and both overflowing requirements checks. Source and decoded objects and contracts match. [Linked output](checks/composition.log)

The v4 and v5 compatibility runs executed 52 original objects and reproduced all 160 artifact files. [v4 results](checks/collections.log) · [v5 results](checks/typed.log)

The remaining historical compatibility selections and the canonical encoder inventory are in progress.
