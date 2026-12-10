# Selected packed windows after affine rebasing

The M1 release CLI built successfully from `be0a2f023bcc09b529cd092df2c23045c203d245`. The reduced scan and frozen Level 12 passed the packed-read validation exercised by the normal pipeline. The reduced scan reached a scalar indexed-read check. Frozen Level 12 and the combined builder reached an allocation owner reference store with the folded-retention witness present.

All six attempts returned exit 1. The reduced writers retained earlier unbound owner loads. The frozen Level 6 source certificate remains incomplete. This checkpoint produced no archive or measurements.

The focused build passed 71 checked-entry tests, including the exact affine rebase and a changed-index mutation.
