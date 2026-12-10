# Standard reduced writer packages and relocated C11 consumers

The same standard Cranelift release CLI used for the [reduced scan](../standard-reduced-scan-c11/) emitted separate v9 packages for the reduced literal-quad and stored writers. Both independent C11 consumers passed relocation, raw inflation and work-boundary checks. Together with the scan receipt, these complete the three reduced fixtures in G2.

Each writer directory contains its exact relocated package, report, link map, consumer binary and checksums. The release CLI build and toolchain records are linked above. The independent [writer consumer source](../production-admission-6f83671/writer-consumer.c) is tracked with the earlier admission evidence. The frozen whole encoders and combined package still need to pass their separate gates.
